"""
Moteur d'import/export générique pour tous les modèles du socle.
Formats : JSON, CSV, XLSX.

Import — 3 étapes :
1. Lire le fichier → liste de dicts.
2. Résoudre les FK par code (ex. 'province_code': 'T' → province=objet).
3. Valider via ModelForm (sans commit) puis sauvegarder en transaction.
"""
import csv
import io
import json
from dataclasses import dataclass, field
from typing import Any, Callable

from django.db import transaction

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill
except ImportError:  # pragma: no cover
    openpyxl = None


# ---------------------------------------------------------------------------
# Lecture des fichiers
# ---------------------------------------------------------------------------
def lire_fichier(fichier) -> list[dict[str, Any]]:
    nom = fichier.name.lower()
    if nom.endswith('.json'):
        return _lire_json(fichier)
    if nom.endswith('.csv'):
        return _lire_csv(fichier)
    if nom.endswith(('.xlsx', '.xls')):
        return _lire_xlsx(fichier)
    raise ValueError(f"Format non supporté : {nom}. Attendu : .json, .csv, .xlsx")


def _lire_json(fichier) -> list[dict]:
    contenu = fichier.read()
    if isinstance(contenu, bytes):
        contenu = contenu.decode('utf-8-sig')
    data = json.loads(contenu)
    if not isinstance(data, list):
        raise ValueError("Le JSON doit être une liste d'objets.")
    return data


def _lire_csv(fichier) -> list[dict]:
    contenu = fichier.read()
    if isinstance(contenu, bytes):
        try:
            contenu = contenu.decode('utf-8-sig')
        except UnicodeDecodeError:
            contenu = contenu.decode('latin-1')
    reader = csv.DictReader(io.StringIO(contenu))
    return [dict(row) for row in reader]


def _lire_xlsx(fichier) -> list[dict]:
    if openpyxl is None:
        raise ValueError("openpyxl n'est pas installé.")
    wb = openpyxl.load_workbook(fichier, data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return []
    entetes = [str(c).strip() if c is not None else f"col_{i}" for i, c in enumerate(rows[0])]
    return [dict(zip(entetes, ligne)) for ligne in rows[1:] if any(v is not None for v in ligne)]


# ---------------------------------------------------------------------------
# Résolution des FK par code
# ---------------------------------------------------------------------------
def resoudre_fk_par_code(row: dict, config_fk: dict) -> tuple[dict, list[str]]:
    """
    config_fk : {
        'province_code': ('province', Province, 'code'),
        'region_code':   ('region',   Region,   'code'),
    }
    Pour chaque clé présente dans row, résout l'objet parent via le code
    et remplace la clé par le nom du champ FK avec l'UUID de l'objet.

    Retourne (row_résolue, erreurs).
    """
    row = dict(row)
    erreurs = []
    for cle_source, (champ_fk, modele, champ_code) in config_fk.items():
        if cle_source not in row:
            continue
        valeur = row.pop(cle_source)
        if valeur in (None, ''):
            continue
        try:
            objet = modele.objects.get(**{champ_code: str(valeur).strip()})
            row[champ_fk] = str(objet.pk)
        except modele.DoesNotExist:
            erreurs.append(f"{cle_source}='{valeur}' : aucun {modele._meta.verbose_name} correspondant.")
        except modele.MultipleObjectsReturned:
            erreurs.append(f"{cle_source}='{valeur}' : plusieurs {modele._meta.verbose_name} correspondent (code non unique).")
    return row, erreurs


# ---------------------------------------------------------------------------
# Validation et exécution
# ---------------------------------------------------------------------------
@dataclass
class ResultatLigne:
    index: int
    data: dict
    valide: bool
    erreurs: list[str] = field(default_factory=list)


@dataclass
class RapportImport:
    lignes: list[ResultatLigne]

    @property
    def total(self) -> int:
        return len(self.lignes)

    @property
    def nb_valides(self) -> int:
        return sum(1 for l in self.lignes if l.valide)

    @property
    def nb_invalides(self) -> int:
        return self.total - self.nb_valides

    @property
    def tous_valides(self) -> bool:
        return self.nb_invalides == 0


def valider_import(fichier, form_class, config_fk=None, fallbacks=None):
    """
    fallbacks : dict {
        'fokontany_code': ('fokontany_libre', Fokontany, 'code'),
    }
    Si une FK définie dans fallbacks est introuvable, sa valeur est copiée
    dans le champ libre indiqué, et la ligne continue sa validation.
    """
    lignes_brutes = lire_fichier(fichier)
    resultats = []
    for i, raw in enumerate(lignes_brutes, start=1):
        raw = {k: (v if v not in ('', None) else None) for k, v in raw.items() if k}
        erreurs_fk = []

        # Fallbacks AVANT résolution FK : détecte les codes introuvables
        if fallbacks:
            for cle_fk, (champ_libre, modele, champ_code) in fallbacks.items():
                if cle_fk in raw and raw[cle_fk]:
                    code = raw[cle_fk]
                    if not modele.objects.filter(**{champ_code: str(code).strip()}).exists():
                        # Basculer en champ libre
                        if not raw.get(champ_libre):
                            raw[champ_libre] = code
                        raw.pop(cle_fk, None)

        if config_fk:
            raw, erreurs_fk = resoudre_fk_par_code(raw, config_fk)

        if erreurs_fk:
            resultats.append(ResultatLigne(index=i, data=raw, valide=False, erreurs=erreurs_fk))
            continue

        form = form_class(data=raw)
        if form.is_valid():
            resultats.append(ResultatLigne(index=i, data=raw, valide=True))
        else:
            erreurs = []
            for champ, msgs in form.errors.items():
                label = form.fields[champ].label if champ in form.fields else champ
                for msg in msgs:
                    erreurs.append(f"{label} : {msg}")
            resultats.append(ResultatLigne(index=i, data=raw, valide=False, erreurs=erreurs))
    return RapportImport(lignes=resultats)


def executer_import(fichier, form_class, config_fk=None, fallbacks=None):
    rapport = valider_import(fichier, form_class, config_fk=config_fk, fallbacks=fallbacks)
    if rapport.tous_valides:
        with transaction.atomic():
            for ligne in rapport.lignes:
                form = form_class(data=ligne.data)
                if form.is_valid():
                    form.save()
    return rapport


# ---------------------------------------------------------------------------
# Export CSV / XLSX
# ---------------------------------------------------------------------------
def exporter_csv(lignes: list[dict], colonnes: list[str]) -> bytes:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=colonnes, extrasaction='ignore')
    writer.writeheader()
    for l in lignes:
        writer.writerow({c: l.get(c, '') for c in colonnes})
    return buf.getvalue().encode('utf-8-sig')


def exporter_xlsx(lignes: list[dict], colonnes: list[str]) -> bytes:
    if openpyxl is None:
        raise ValueError("openpyxl n'est pas installé.")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(colonnes)
    for cell in ws[1]:
        cell.font = Font(bold=True, color='FFFFFF')
        cell.fill = PatternFill(start_color='0D6E6E', end_color='0D6E6E', fill_type='solid')
    for l in lignes:
        ws.append([l.get(c, '') for c in colonnes])
    for i, col in enumerate(colonnes, start=1):
        max_len = max(len(str(col)), *(len(str(l.get(col, ''))) for l in lignes)) if lignes else len(col)
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = min(max_len + 2, 50)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def exporter_lignes(queryset, colonnes: list[tuple[str, str]]) -> list[dict]:
    """
    colonnes : liste de tuples (chemin_orm, nom_colonne_export)
    Exemple :
        [
            ('code', 'code'),
            ('nom', 'nom'),
            ('province__code', 'province_code'),
        ]
    Retourne une liste de dicts avec les clés = nom_colonne_export.
    """
    chemins = [c[0] for c in colonnes]
    noms = [c[1] for c in colonnes]
    lignes = []
    for row in queryset.values(*chemins):
        ligne = {}
        for chemin, nom in zip(chemins, noms):
            valeur = row.get(chemin)
            # None → chaîne vide pour CSV/Excel
            ligne[nom] = '' if valeur is None else valeur
        lignes.append(ligne)
    return lignes



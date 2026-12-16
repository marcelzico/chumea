"""
Uniformise `ctx['url_retour']` dans toutes les vues web :
- Remplace `'app:name'` par `reverse('app:name')`.
- Gère les cas avec pk via un mapping explicite.
- Signale les vues où le retour doit pointer vers un détail (avec pk).
"""
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / 'chumea_base'

# Noms d'URL qui nécessitent un argument pk
ARGS_MAP = {
    'utilisateur_web:utilisateur_detail': 'self.object.pk',
    'patients_web:patient_detail': 'self.object.pk',
    # Pour set_password (vue fonctionnelle), on gère à part
}

# Pattern : ctx['url_retour'] = 'app:name'
PATTERN = re.compile(r"ctx\['url_retour'\]\s*=\s*'([^']+)'")


def convertir(match):
    nom = match.group(1)
    if nom in ARGS_MAP:
        return f"ctx['url_retour'] = reverse('{nom}', args=[{ARGS_MAP[nom]}])"
    return f"ctx['url_retour'] = reverse('{nom}')"


def migrer(chemin: Path):
    texte = chemin.read_text(encoding='utf-8')
    nouveau = PATTERN.sub(convertir, texte)
    if nouveau != texte:
        chemin.write_text(nouveau, encoding='utf-8')
        n = len(PATTERN.findall(texte))
        print(f'✓ {chemin.relative_to(BASE.parent)} — {n} occurrence(s)')


if __name__ == '__main__':
    for app in ['geographie', 'referentiels', 'utilisateur', 'permissions', 'patients']:
        f = BASE / app / 'views_web.py'
        if f.exists():
            migrer(f)

    print('\n⚠️  Vérifiez manuellement les vues UpdateView avec retour au détail :')
    print('   - utilisateur_web:utilisateur_detail')
    print('   - patients_web:patient_detail')
    
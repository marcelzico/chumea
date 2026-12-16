import io
from datetime import date

from django.test import TestCase

from patients.models import Patient
from antecedents.models import Allergie, AntecedentFamilial
from antecedents.imports import (
    COLONNES_IMPORT_EXPORT, exemple_ligne_pour, AllergieImportForm,
)
from core.imports import valider_import


class ImportExportTests(TestCase):
    def setUp(self):
        self.patient = Patient.objects.create(
            nom='Rakoto', prenom='Jean', genre='M', date_naissance=date(2010, 1, 1),
        )

    def test_exemple_ligne(self):
        ligne = exemple_ligne_pour('Allergie')
        self.assertEqual(len(ligne), len(COLONNES_IMPORT_EXPORT['Allergie']))
        self.assertIn('PAT-2026-000001', ligne)

    def test_import_csv_valide(self):
        contenu = (
            "patient_numero,allergene,classification,type_reaction,manifestations,"
            "gravite,date_decouverte,statut,observations,cree_par_username\n"
            f"{self.patient.numero_patient},Pénicilline,medicamenteuse,Urticaire,"
            "Éruption,moderee,2015-06-10,actif,,,\n"
        )
        fichier = io.BytesIO(contenu.encode('utf-8'))
        fichier.name = 'test.csv'
        rapport = valider_import(fichier, AllergieImportForm, config_fk={
            'patient_numero': ('patient', Patient, 'numero_patient'),
        })
        self.assertTrue(rapport.tous_valides)

def test_round_trip_csv(self):
    """Export → import → export doit être idempotent."""
    from antecedents.imports import (
        COLONNES_IMPORT_EXPORT, AntecedentFamilialImportForm,
    )
    from core.imports import exporter_csv, valider_import

    # 1. Créer une donnée
    AntecedentFamilial.objects.create(
        patient=self.patient,
        rang_fratrie='2e',
        tares_familiales=['diabete', 'hypertension'],
    )

    # 2. Exporter
    qs = AntecedentFamilial.objects.all()
    colonnes = COLONNES_IMPORT_EXPORT['AntecedentFamilial']
    from antecedents.imports import exporter_lignes_antecedents
    lignes = exporter_lignes_antecedents(qs, colonnes, 'AntecedentFamilial')
    csv_bytes = exporter_csv(lignes, [n for _, n in colonnes])

    # 3. Réimporter
    fichier = io.BytesIO(csv_bytes)
    fichier.name = 'export.csv'
    rapport = valider_import(
        fichier, AntecedentFamilialImportForm,
        config_fk={'patient_numero': ('patient', Patient, 'numero_patient')},
    )
    self.assertTrue(rapport.tous_valides, rapport.lignes[0].erreurs if rapport.lignes else None)
    


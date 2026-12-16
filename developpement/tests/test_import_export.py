import io
from datetime import date

from django.test import TestCase

from core.imports import valider_import, executer_import, exporter_lignes
from patients.models import Patient
from developpement.models import DeveloppementPsychomoteur
from developpement.forms import (
    DeveloppementPsychomoteurImportForm,
    FK_CONFIG, COLONNES_IMPORT_EXPORT,
)


class DPMImportExportTest(TestCase):
    def setUp(self):
        self.patient = Patient.objects.create(
            numero_patient='PAT-2026-000001', nom='Rakoto', prenom='Jean',
            genre='F', date_naissance=date(2015, 5, 10),
        )

    def _csv(self, contenu: str):
        f = io.BytesIO(contenu.encode('utf-8-sig'))
        f.name = 'test.csv'
        return f

    def test_import_round_trip(self):
        csv_data = (
            "patient_numero,date_evaluation,conclusion,observations\n"
            "PAT-2026-000001,2025-01-10,normal,\n"
        )
        rapport = executer_import(
            self._csv(csv_data), DeveloppementPsychomoteurImportForm,
            config_fk=FK_CONFIG['DeveloppementPsychomoteur'],
        )
        self.assertTrue(rapport.tous_valides, msg=[l.erreurs for l in rapport.lignes])
        self.assertEqual(DeveloppementPsychomoteur.objects.count(), 1)

    def test_import_patient_introuvable(self):
        csv_data = "patient_numero,date_evaluation,conclusion\nUNKNOWN,2025-01-01,normal\n"
        rapport = valider_import(
            self._csv(csv_data), DeveloppementPsychomoteurImportForm,
            config_fk=FK_CONFIG['DeveloppementPsychomoteur'],
        )
        self.assertFalse(rapport.tous_valides)



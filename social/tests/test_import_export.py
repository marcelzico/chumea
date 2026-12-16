import io
from datetime import date

from django.test import TestCase

from core.imports import valider_import, executer_import, exporter_lignes
from patients.models import Patient
from social.models import Social
from social.forms import SocialImportForm, FK_CONFIG, COLONNES_IMPORT_EXPORT


class SocialImportExportTest(TestCase):
    def setUp(self):
        self.patient = Patient.objects.create(
            numero_patient='PAT-2026-000001', nom='Rakoto', prenom='Jean',
            genre='F', date_naissance=date(1995, 5, 10),
        )

    def _csv(self, contenu: str):
        f = io.BytesIO(contenu.encode('utf-8-sig'))
        f.name = 'test.csv'
        return f

    def test_import_round_trip(self):
        csv_data = (
            "patient_numero,nom_mere,age_mere,profession_mere,education_mere,mere_vivant,"
            "nom_pere,age_pere,profession_pere,education_pere,pere_vivant,"
            "statut_marital,type_maison,nombre_chambres,nombre_personnes,"
            "eau,eau_traitee,toilette,eclairage,combustible,niveau_social,observations\n"
            "PAT-2026-000001,Rasoanaivo,28,Ménagère,secondaire,true,"
            "Rakoto,32,Chauffeur,primaire,true,"
            "marie,semi_dur,2,5,"
            "borne,true,wc_latrine,electricite,charbon,moyen,\n"
        )
        rapport = executer_import(
            self._csv(csv_data), SocialImportForm, config_fk=FK_CONFIG['Social'],
        )
        self.assertTrue(rapport.tous_valides, msg=[l.erreurs for l in rapport.lignes])
        self.assertEqual(Social.objects.count(), 1)

        lignes = exporter_lignes(Social.objects.all(), COLONNES_IMPORT_EXPORT['Social'])
        self.assertEqual(len(lignes), 1)
        self.assertEqual(lignes[0]['patient_numero'], 'PAT-2026-000001')
        self.assertEqual(lignes[0]['nom_mere'], 'Rasoanaivo')

    def test_import_patient_introuvable(self):
        csv_data = "patient_numero,nom_mere\nUNKNOWN,Mère\n"
        rapport = valider_import(
            self._csv(csv_data), SocialImportForm, config_fk=FK_CONFIG['Social'],
        )
        self.assertFalse(rapport.tous_valides)
        self.assertEqual(Social.objects.count(), 0)

    def test_import_doublon_one_to_one(self):
        Social.objects.create(patient=self.patient)
        csv_data = "patient_numero,nom_mere\nPAT-2026-000001,Autre\n"
        rapport = valider_import(
            self._csv(csv_data), SocialImportForm, config_fk=FK_CONFIG['Social'],
        )
        # Le ModelForm va échouer sur la contrainte OneToOne
        self.assertFalse(rapport.tous_valides)
        
        

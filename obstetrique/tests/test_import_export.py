import io
from datetime import date

from django.test import TestCase

from core.imports import valider_import, executer_import, exporter_lignes
from patients.models import Patient
from obstetrique.models import Grossesse
from obstetrique.forms import GrossesseImportForm, FK_CONFIG, COLONNES_IMPORT_EXPORT


class GrossesseImportExportTest(TestCase):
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
            "patient_numero,gravida,parite,avortement,nombre_enfant,"
            "cpn_debut,cpn_debut_approximative,cpn_nombre,cpn_rythme,cpn_lieu,vat_nombre,"
            "serologie_faite,serologie_resultat,echographie_nombre,echographie_resultat,"
            "pathologie_grossesse,leucorrhee_couleur,leucorrhee_odeur,leucorrhee_quantite,"
            "leucorrhee_traitee,prise_faf,duree_faf_mois,"
            "prise_medicament,prise_tabac,prise_alcool,prise_decoction,"
            "note_grossesse,conclusion\n"
            'PAT-2026-000001,2,1,0,1,2025-10-15,false,4,Mensuel,CSB,2,'
            '"{"vih":true}","{"vih":"negatif"}",2,Évolutive,'
            ',,,,false,true,3,'
            ',false,false,false,'
            ',en_cours\n'
        )
        rapport = executer_import(
            self._csv(csv_data), GrossesseImportForm, config_fk=FK_CONFIG['Grossesse'],
        )
        self.assertTrue(rapport.tous_valides, msg=[l.erreurs for l in rapport.lignes])
        self.assertEqual(Grossesse.objects.count(), 1)

        lignes = exporter_lignes(Grossesse.objects.all(), COLONNES_IMPORT_EXPORT['Grossesse'])
        self.assertEqual(len(lignes), 1)
        self.assertEqual(lignes[0]['patient_numero'], 'PAT-2026-000001')

    def test_import_patient_introuvable(self):
        csv_data = "patient_numero,gravida\nUNKNOWN,1\n"
        rapport = valider_import(
            self._csv(csv_data), GrossesseImportForm, config_fk=FK_CONFIG['Grossesse'],
        )
        self.assertFalse(rapport.tous_valides)


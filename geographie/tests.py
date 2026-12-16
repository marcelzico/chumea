from io import BytesIO
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from core.imports import exporter_csv, exporter_lignes, valider_import
from .models import Province, Region
from .forms import RegionForm, FK_CONFIG


class RoundTripTests(TestCase):

    def setUp(self):
        self.p = Province.objects.create(code='T', nom='Antananarivo')
        Region.objects.create(province=self.p, code='ANL', nom='Analamanga')

    def test_export_region_a_les_memes_colonnes_que_import(self):
        lignes = exporter_lignes(
            Region.objects.all(),
            [('province__code', 'province_code'), ('code', 'code'), ('nom', 'nom')],
        )
        self.assertEqual(list(lignes[0].keys()), ['province_code', 'code', 'nom'])
        self.assertEqual(lignes[0]['province_code'], 'T')

    def test_roundtrip_region(self):
        # Export
        lignes = exporter_lignes(
            Region.objects.all(),
            [('province__code', 'province_code'), ('code', 'code'), ('nom', 'nom')],
        )
        csv_bytes = exporter_csv(lignes, ['province_code', 'code', 'nom'])

        # Reset BDD
        Region.objects.all().delete(hard=True) if hasattr(Region.objects, 'hard_delete') else Region.all_objects.all().delete()

        # Réimport
        fichier = SimpleUploadedFile('regions.csv', csv_bytes, content_type='text/csv')
        rapport = valider_import(fichier, RegionForm, config_fk=FK_CONFIG['Region'])
        self.assertTrue(rapport.tous_valides, rapport.lignes[0].erreurs if rapport.lignes else '')
        


from django.db import models

from core.models import BaseModel


class Province(BaseModel):
    nom = models.CharField(max_length=128, unique=True, verbose_name='Nom')
    code = models.CharField(max_length=16, unique=True, verbose_name='Code')

    class Meta(BaseModel.Meta):
        verbose_name = 'Province'
        verbose_name_plural = 'Provinces'

    def __str__(self):
        return self.nom


class Region(BaseModel):
    province = models.ForeignKey(
        Province, on_delete=models.CASCADE, related_name='regions',
        verbose_name='Province',
    )
    nom = models.CharField(max_length=128, verbose_name='Nom')
    code = models.CharField(max_length=16, unique=True, verbose_name='Code')

    class Meta(BaseModel.Meta):
        verbose_name = 'Région'
        verbose_name_plural = 'Régions'

    def __str__(self):
        return self.nom
    
    @property
    def nom_complet(self):
        return f"{self.province.nom} → {self.nom}"


class District(BaseModel):
    region = models.ForeignKey(
        Region, on_delete=models.CASCADE, related_name='districts',
        verbose_name='Région',
    )
    nom = models.CharField(max_length=128, verbose_name='Nom')
    code = models.CharField(max_length=16, unique=True, verbose_name='Code')

    class Meta(BaseModel.Meta):
        verbose_name = 'District'
        verbose_name_plural = 'Districts'

    def __str__(self):
        return self.nom

    @property
    def nom_complet(self):
        return f"{self.region.nom} → {self.nom}"


class Commune(BaseModel):
    district = models.ForeignKey(
        District, on_delete=models.CASCADE, related_name='communes',
        verbose_name='District',
    )
    nom = models.CharField(max_length=128, verbose_name='Nom')
    code = models.CharField(max_length=16, unique=True, verbose_name='Code')

    class Meta(BaseModel.Meta):
        verbose_name = 'Commune'
        verbose_name_plural = 'Communes'

    def __str__(self):
        return self.nom
    
    @property
    def nom_complet(self):
        return f"{self.district.nom} → {self.nom}"


class Fokontany(BaseModel):
    commune = models.ForeignKey(
        Commune, on_delete=models.CASCADE, related_name='fokontany',
        verbose_name='Commune',
    )
    nom = models.CharField(max_length=128, verbose_name='Nom')
    code = models.CharField(max_length=32, unique=True, verbose_name='Code')

    class Meta(BaseModel.Meta):
        verbose_name = 'Fokontany'
        verbose_name_plural = 'Fokontany'

    def __str__(self):
        return self.nom

    @property
    def nom_complet(self):
        return f"{self.commune.nom} → {self.nom}"

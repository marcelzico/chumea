from django.contrib import admin

from core.admin import BaseModelAdmin
from .models import Province, Region, District, Commune, Fokontany


class RegionInline(admin.TabularInline):
    model = Region
    extra = 0
    fields = ('code', 'nom')
    show_change_link = True


class DistrictInline(admin.TabularInline):
    model = District
    extra = 0
    fields = ('code', 'nom')
    show_change_link = True


class CommuneInline(admin.TabularInline):
    model = Commune
    extra = 0
    fields = ('code', 'nom')
    show_change_link = True


class FokontanyInline(admin.TabularInline):
    model = Fokontany
    extra = 0
    fields = ('code', 'nom')
    show_change_link = True


@admin.register(Province)
class ProvinceAdmin(BaseModelAdmin):
    list_display = ('code', 'nom', 'is_deleted')
    search_fields = ('code', 'nom')
    inlines = [RegionInline]


@admin.register(Region)
class RegionAdmin(BaseModelAdmin):
    list_display = ('code', 'nom', 'province', 'is_deleted')
    list_filter = ('province',)
    search_fields = ('code', 'nom')
    inlines = [DistrictInline]


@admin.register(District)
class DistrictAdmin(BaseModelAdmin):
    list_display = ('code', 'nom', 'region', 'is_deleted')
    list_filter = ('region',)
    search_fields = ('code', 'nom')
    inlines = [CommuneInline]


@admin.register(Commune)
class CommuneAdmin(BaseModelAdmin):
    list_display = ('code', 'nom', 'district', 'is_deleted')
    list_filter = ('district',)
    search_fields = ('code', 'nom')
    inlines = [FokontanyInline]


@admin.register(Fokontany)
class FokontanyAdmin(BaseModelAdmin):
    list_display = ('code', 'nom', 'commune', 'is_deleted')
    list_filter = ('commune',)
    search_fields = ('code', 'nom')
    


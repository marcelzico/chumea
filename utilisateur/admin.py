from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import UserChangeForm, UserCreationForm

from core.admin import BaseModelAdmin
from .models import (
    Profil, Utilisateur, Doctor, Nurse, Administrator,
    Intern, Student, ResponsableService,
)


class UtilisateurChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = Utilisateur


class UtilisateurCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Utilisateur
        fields = ('email', 'nom', 'prenom', 'profil_code')


@admin.register(Utilisateur)
class UtilisateurAdmin(BaseUserAdmin, BaseModelAdmin):
    form = UtilisateurChangeForm
    add_form = UtilisateurCreationForm
    model = Utilisateur

    list_display = ('email', 'nom', 'prenom', 'profil_code', 'is_active', 'is_staff', 'is_deleted')
    list_filter = ('profil_code', 'is_active', 'is_staff', 'is_superuser')
    search_fields = ('email', 'nom', 'prenom')
    ordering = ('nom', 'prenom')

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Identité', {'fields': ('nom', 'prenom', 'telephone')}),
        ('Profil', {'fields': ('profil', 'profil_code', 'specialite')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Dates', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'nom', 'prenom', 'profil_code', 'password1', 'password2'),
        }),
    )


@admin.register(Profil)
class ProfilAdmin(BaseModelAdmin):
    list_display = ('code', 'libelle', 'is_deleted')
    search_fields = ('code', 'libelle')


# Proxy admins (vues filtrées)
class _ProfilProxyAdmin(UtilisateurAdmin):
    profil_code_filter = None

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if self.profil_code_filter:
            return qs.filter(profil_code=self.profil_code_filter)
        return qs


@admin.register(Doctor)
class DoctorAdmin(_ProfilProxyAdmin):
    profil_code_filter = 'medecin'


@admin.register(Nurse)
class NurseAdmin(_ProfilProxyAdmin):
    profil_code_filter = 'infirmier'


@admin.register(Administrator)
class AdministratorAdmin(_ProfilProxyAdmin):
    profil_code_filter = 'administrateur'


@admin.register(Intern)
class InternAdmin(_ProfilProxyAdmin):
    profil_code_filter = 'stagiaire'


@admin.register(Student)
class StudentAdmin(_ProfilProxyAdmin):
    profil_code_filter = 'etudiant'


@admin.register(ResponsableService)
class ResponsableServiceAdmin(_ProfilProxyAdmin):
    profil_code_filter = 'responsable_service'


from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from core.forms import BootstrapFormMixin
from .models import Profil, Utilisateur
from .constants import PROFIL_CHOICES, SPECIALITE_CHOICES


class LoginForm(AuthenticationForm):
    username = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'autofocus': True}),
    )
    password = forms.CharField(
        label='Mot de passe',
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
    )


# ===========================================================================
# Profil
# ===========================================================================
class ProfilForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Profil
        fields = ['code', 'libelle', 'description']
        widgets = {
            'code': forms.TextInput(attrs={'placeholder': 'ex. medecin'}),
            'libelle': forms.TextInput(attrs={'placeholder': 'ex. Médecin'}),
        }


# ===========================================================================
# Création d'utilisateur (avec mot de passe)
# ===========================================================================
class UtilisateurCreateForm(BootstrapFormMixin, forms.ModelForm):
    password1 = forms.CharField(
        label='Mot de passe',
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
        help_text='Minimum 8 caractères.',
    )
    password2 = forms.CharField(
        label='Confirmer le mot de passe',
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
    )

    class Meta:
        model = Utilisateur
        fields = [
            'email', 'nom', 'prenom', 'telephone',
            'profil', 'profil_code', 'specialite',
        ]
        widgets = {
            'email': forms.EmailInput(attrs={'placeholder': 'prenom.nom@chumea.mg'}),
            'nom': forms.TextInput(attrs={'placeholder': 'Rakoto'}),
            'prenom': forms.TextInput(attrs={'placeholder': 'Jean'}),
            'telephone': forms.TextInput(attrs={'placeholder': '+261 34 000 0000'}),
            'specialite': forms.Select(choices=[('', '---------')] + SPECIALITE_CHOICES),
        }

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password1')
        p2 = cleaned.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'Les mots de passe ne correspondent pas.')
        if p1:
            try:
                validate_password(p1)
            except ValidationError as e:
                self.add_error('password1', e)
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        user.is_active = True
        if commit:
            user.save()
        return user


# ===========================================================================
# Mise à jour (sans mot de passe)
# ===========================================================================
class UtilisateurUpdateForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Utilisateur
        fields = [
            'email', 'nom', 'prenom', 'telephone',
            'profil', 'profil_code', 'specialite',
            'is_active', 'is_staff',
        ]
        widgets = {
            'specialite': forms.Select(choices=[('', '---------')] + SPECIALITE_CHOICES),
        }

    def __init__(self, *args, **kwargs):
        self.current_user = kwargs.pop('current_user', None)
        super().__init__(*args, **kwargs)
        # Seul un staff/superuser peut modifier is_staff
        if not (self.current_user and (self.current_user.is_staff or self.current_user.is_superuser)):
            self.fields.pop('is_staff', None)


# ===========================================================================
# Réinitialisation de mot de passe
# ===========================================================================
class SetPasswordForm(BootstrapFormMixin, forms.Form):
    password1 = forms.CharField(
        label='Nouveau mot de passe',
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
    )
    password2 = forms.CharField(
        label='Confirmer le nouveau mot de passe',
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
    )

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password1')
        p2 = cleaned.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'Les mots de passe ne correspondent pas.')
        if p1:
            try:
                validate_password(p1, self.user)
            except ValidationError as e:
                self.add_error('password1', e)
        return cleaned


# ===========================================================================
# Import / Export — source de vérité
# ===========================================================================
FK_CONFIG = {
    'Profil': {},
    'Utilisateur': {
        'profil_code': {
            'champ_fk': 'profil',
            'modele': Profil,
            'criteres': ['code'],
            'extra': {},
        },
    },
}

COLONNES_IMPORT_EXPORT = {
    'Profil': [
        ('code', 'code'),
        ('libelle', 'libelle'),
        ('description', 'description'),
    ],
    # À l'import, `password` est obligatoire (hashé). À l'export, il est masqué.
    'Utilisateur': [
        ('email', 'email'),
        ('nom', 'nom'),
        ('prenom', 'prenom'),
        ('telephone', 'telephone'),
        ('profil__code', 'profil_code'),
        ('specialite', 'specialite'),
        ('is_active', 'is_active'),
    ],
    'UtilisateurImport': [
        ('email', 'email'),
        ('nom', 'nom'),
        ('prenom', 'prenom'),
        ('telephone', 'telephone'),
        ('profil__code', 'profil_code'),
        ('specialite', 'specialite'),
        ('is_active', 'is_active'),
        ('password', 'password'),  # clair → hashé
    ],
}

ORDRE_EXPORT = {
    'Profil': None,
    'Utilisateur': None,
}


_EXEMPLES_VALEURS = {
    'code': 'CODE',
    'libelle': 'Libellé',
    'description': 'Description',
    'email': 'email@chumea.mg',
    'nom': 'Nom',
    'prenom': 'Prénom',
    'telephone': '+261 34 000 0000',
    'profil_code': 'medecin',
    'specialite': 'pediatrie',
    'is_active': 'true',
    'password': 'MotDePasse123!',
}


def exemple_ligne_pour(modele_label: str) -> list[str]:
    colonnes = COLONNES_IMPORT_EXPORT.get(f'{modele_label}Import', COLONNES_IMPORT_EXPORT[modele_label])
    return [_EXEMPLES_VALEURS.get(nom, '') for _, nom in colonnes]


# ===========================================================================
# Import / Export — formulaires
# ===========================================================================
class ImportFileForm(BootstrapFormMixin, forms.Form):
    fichier = forms.FileField(
        label='Fichier à importer',
        help_text='Formats acceptés : JSON, CSV, XLSX.',
    )
    mode = forms.ChoiceField(
        label='Mode',
        choices=[
            ('valider', 'Valider uniquement (prévisualisation)'),
            ('executer', 'Valider et importer'),
        ],
        initial='valider',
        widget=forms.RadioSelect,
    )


class ExportForm(BootstrapFormMixin, forms.Form):
    format = forms.ChoiceField(
        label='Format',
        choices=[('csv', 'CSV'), ('xlsx', 'Excel (XLSX)')],
        initial='csv',
    )


# ===========================================================================
# Formulaire d'import spécialisé utilisateur (hash du mot de passe)
# ===========================================================================
class UtilisateurImportForm(BootstrapFormMixin, forms.ModelForm):
    """
    Formulaire utilisé UNIQUEMENT par le moteur d'import.
    Ne pas confondre avec UtilisateurCreateForm (qui gère password1/password2).
    """
    password = forms.CharField(
        label='Mot de passe (en clair, sera hashé)',
        required=True,
        widget=forms.PasswordInput(),
    )

    class Meta:
        model = Utilisateur
        fields = ['email', 'nom', 'prenom', 'telephone', 'profil', 'specialite', 'is_active']

    def clean_is_active(self):
        # À l'import, une valeur vide ou "true"/"1"/"oui" → True ; sinon False
        val = self.cleaned_data.get('is_active')
        return val if val is not None else True

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if not user.profil_code and user.profil:
            user.profil_code = user.profil.code
        if commit:
            user.save()
        return user


def exemple_ligne_pour(modele_label: str) -> list[str]:
    colonnes = COLONNES_IMPORT_EXPORT.get(
        f'{modele_label}Import',
        COLONNES_IMPORT_EXPORT[modele_label],
    )
    return [_EXEMPLES_VALEURS.get(nom, '') for _, nom in colonnes]


FK_CONFIG = {
    'Profil': {},
    'Utilisateur': {
        'profil_code': ('profil', Profil, 'code'),   # ← tuple simple
    },
}

from django import forms
from django.forms import inlineformset_factory


class BootstrapFormMixin:
    """Applique automatiquement les classes Bootstrap 5 aux widgets."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            widget = field.widget
            existing = widget.attrs.get('class', '')
            if isinstance(widget, (forms.Select, forms.SelectMultiple)):
                css = 'form-select'
            elif isinstance(widget, forms.CheckboxInput):
                css = 'form-check-input'
            elif isinstance(widget, forms.Textarea):
                css = 'form-control'
                widget.attrs.setdefault('rows', 3)
            else:
                css = 'form-control'
            widget.attrs['class'] = f'{existing} {css}'.strip()
            if field.required:
                widget.attrs.setdefault('required', 'required')


class SearchForm(forms.Form):
    q = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Rechercher…', 'autocomplete': 'off'}),
    )


def make_inline_formset(parent_model, child_model, child_fields, extra=1, can_delete=True):
    """
    Fabrique un inline formset prêt à l'emploi pour un formulaire parent.
    Utilisé dans les vues Create/Update avec le contexte 'inlines'.
    """
    class InlineChildForm(BootstrapFormMixin, forms.ModelForm):
        class Meta:
            model = child_model
            fields = child_fields

    FormSet = inlineformset_factory(
        parent_model, child_model,
        form=InlineChildForm,
        extra=extra,
        can_delete=can_delete,
        fields=child_fields,
    )
    return FormSet


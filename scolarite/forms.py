from django import forms
from django.utils.translation import gettext_lazy as _

from .models import AnneeScolaire, Classe, EmploiDuTemps, Matiere


class AnneeScolaireForm(forms.ModelForm):
    class Meta:
        model = AnneeScolaire
        fields = ["libelle", "date_debut", "date_fin", "est_active"]
        widgets = {
            "date_debut": forms.DateInput(attrs={"type": "date"}),
            "date_fin": forms.DateInput(attrs={"type": "date"}),
        }

    def clean(self):
        cleaned_data = super().clean()
        date_debut = cleaned_data.get("date_debut")
        date_fin = cleaned_data.get("date_fin")
        if date_debut and date_fin and date_fin <= date_debut:
            raise forms.ValidationError(_("La date de fin doit être postérieure à la date de début."))
        return cleaned_data


class ClasseForm(forms.ModelForm):
    class Meta:
        model = Classe
        fields = ["nom", "niveau", "annee_scolaire"]

    def __init__(self, *args, annee_initiale=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["annee_scolaire"].queryset = AnneeScolaire.objects.all()
        if annee_initiale is not None and not self.instance.pk:
            self.fields["annee_scolaire"].initial = annee_initiale


class MatiereForm(forms.ModelForm):
    class Meta:
        model = Matiere
        fields = ["nom", "coefficient"]


class EmploiDuTempsForm(forms.ModelForm):
    class Meta:
        model = EmploiDuTemps
        fields = ["classe", "matiere", "enseignant", "jour", "heure_debut", "heure_fin"]
        widgets = {
            "heure_debut": forms.TimeInput(attrs={"type": "time"}),
            "heure_fin": forms.TimeInput(attrs={"type": "time"}),
        }

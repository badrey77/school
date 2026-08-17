from django import forms

from .models import Classe, EmploiDuTemps, Matiere


class ClasseForm(forms.ModelForm):
    class Meta:
        model = Classe
        fields = ["nom", "niveau", "annee_scolaire"]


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

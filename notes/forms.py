from django import forms

from .models import Evaluation


class EvaluationForm(forms.ModelForm):
    class Meta:
        model = Evaluation
        fields = ["matiere", "classe", "type", "date", "trimestre"]
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, enseignant=None, **kwargs):
        super().__init__(*args, **kwargs)
        if enseignant is not None:
            self.fields["matiere"].queryset = enseignant.matieres.all()
            self.fields["classe"].queryset = enseignant.classes.all()

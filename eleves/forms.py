from django import forms
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _

from .models import Absence, Eleve

Utilisateur = get_user_model()


class EleveForm(forms.ModelForm):
    username = forms.CharField(label=_("Nom d'utilisateur"))
    password = forms.CharField(
        label=_("Mot de passe"), widget=forms.PasswordInput, required=False,
        help_text=_("Laisser vide pour conserver le mot de passe actuel (modification)."),
    )
    email = forms.EmailField(label=_("Email"), required=False)

    class Meta:
        model = Eleve
        fields = [
            "matricule",
            "nom",
            "prenom",
            "date_naissance",
            "sexe",
            "adresse",
            "classe",
            "statut",
        ]
        widgets = {
            "date_naissance": forms.DateInput(attrs={"type": "date"}),
            "adresse": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields["username"].initial = self.instance.utilisateur.username
            self.fields["email"].initial = self.instance.utilisateur.email

    def clean_username(self):
        username = self.cleaned_data["username"]
        qs = Utilisateur.objects.filter(username=username)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.utilisateur_id)
        if qs.exists():
            raise forms.ValidationError(_("Ce nom d'utilisateur est déjà pris."))
        return username

    def save(self, commit=True):
        eleve = super().save(commit=False)
        if eleve.pk:
            utilisateur = eleve.utilisateur
        else:
            utilisateur = Utilisateur(role=Utilisateur.Role.ELEVE)

        utilisateur.username = self.cleaned_data["username"]
        utilisateur.first_name = eleve.prenom
        utilisateur.last_name = eleve.nom
        utilisateur.email = self.cleaned_data.get("email", "")
        utilisateur.role = Utilisateur.Role.ELEVE
        password = self.cleaned_data.get("password")
        if password:
            utilisateur.set_password(password)
        elif not utilisateur.pk:
            utilisateur.set_unusable_password()
        utilisateur.save()

        eleve.utilisateur = utilisateur
        if commit:
            eleve.save()
        return eleve


class AbsenceForm(forms.ModelForm):
    class Meta:
        model = Absence
        fields = ["eleve", "date", "justifiee", "motif"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "motif": forms.Textarea(attrs={"rows": 2}),
        }

from django import forms
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _

from .models import Enseignant

Utilisateur = get_user_model()


class EnseignantForm(forms.ModelForm):
    username = forms.CharField(label=_("Nom d'utilisateur"))
    first_name = forms.CharField(label=_("Prénom"))
    last_name = forms.CharField(label=_("Nom"))
    email = forms.EmailField(label=_("Email"), required=False)
    password = forms.CharField(
        label=_("Mot de passe"), widget=forms.PasswordInput, required=False,
        help_text=_("Laisser vide pour conserver le mot de passe actuel (modification)."),
    )

    class Meta:
        model = Enseignant
        fields = ["matricule", "matieres", "classes"]
        widgets = {
            "matieres": forms.CheckboxSelectMultiple,
            "classes": forms.CheckboxSelectMultiple,
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields["username"].initial = self.instance.utilisateur.username
            self.fields["first_name"].initial = self.instance.utilisateur.first_name
            self.fields["last_name"].initial = self.instance.utilisateur.last_name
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
        enseignant = super().save(commit=False)
        if enseignant.pk:
            utilisateur = enseignant.utilisateur
        else:
            utilisateur = Utilisateur(role=Utilisateur.Role.ENSEIGNANT)

        utilisateur.username = self.cleaned_data["username"]
        utilisateur.first_name = self.cleaned_data["first_name"]
        utilisateur.last_name = self.cleaned_data["last_name"]
        utilisateur.email = self.cleaned_data.get("email", "")
        utilisateur.role = Utilisateur.Role.ENSEIGNANT
        password = self.cleaned_data.get("password")
        if password:
            utilisateur.set_password(password)
        elif not utilisateur.pk:
            utilisateur.set_unusable_password()
        utilisateur.save()

        enseignant.utilisateur = utilisateur
        if commit:
            enseignant.save()
            self.save_m2m()
        return enseignant

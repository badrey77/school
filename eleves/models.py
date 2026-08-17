from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class Eleve(models.Model):
    class Sexe(models.TextChoices):
        M = "M", _("Masculin")
        F = "F", _("Féminin")

    class Statut(models.TextChoices):
        ACTIF = "actif", _("Actif")
        TRANSFERE = "transfere", _("Transféré")
        DIPLOME = "diplome", _("Diplômé")
        ABANDON = "abandon", _("Abandon")

    utilisateur = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="eleve",
        verbose_name=_("utilisateur"),
    )
    matricule = models.CharField(max_length=20, unique=True, verbose_name=_("matricule"))
    nom = models.CharField(max_length=100, verbose_name=_("nom"))
    prenom = models.CharField(max_length=100, verbose_name=_("prénom"))
    date_naissance = models.DateField(verbose_name=_("date de naissance"))
    sexe = models.CharField(max_length=1, choices=Sexe.choices, verbose_name=_("sexe"))
    adresse = models.TextField(blank=True, verbose_name=_("adresse"))
    classe = models.ForeignKey(
        "scolarite.Classe", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="eleves", verbose_name=_("classe"),
    )
    date_inscription = models.DateField(auto_now_add=True, verbose_name=_("date d'inscription"))
    statut = models.CharField(
        max_length=20, choices=Statut.choices, default=Statut.ACTIF, verbose_name=_("statut")
    )

    class Meta:
        ordering = ["nom", "prenom"]
        verbose_name = _("élève")
        verbose_name_plural = _("élèves")

    def __str__(self):
        return f"{self.nom} {self.prenom} ({self.matricule})"


class Parent(models.Model):
    utilisateur = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="parent",
        verbose_name=_("utilisateur"),
    )
    eleves = models.ManyToManyField(Eleve, related_name="parents", blank=True, verbose_name=_("élèves"))
    telephone = models.CharField(max_length=20, blank=True, verbose_name=_("téléphone"))

    class Meta:
        verbose_name = _("parent")
        verbose_name_plural = _("parents")

    def __str__(self):
        return self.utilisateur.get_full_name() or self.utilisateur.username


class Absence(models.Model):
    eleve = models.ForeignKey(
        Eleve, on_delete=models.CASCADE, related_name="absences", verbose_name=_("élève")
    )
    date = models.DateField(verbose_name=_("date"))
    justifiee = models.BooleanField(default=False, verbose_name=_("justifiée"))
    motif = models.TextField(blank=True, verbose_name=_("motif"))

    class Meta:
        ordering = ["-date"]
        verbose_name = _("absence")
        verbose_name_plural = _("absences")

    def __str__(self):
        return f"{self.eleve} - {self.date}"

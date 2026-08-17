from django.conf import settings
from django.db import models


class Eleve(models.Model):
    class Sexe(models.TextChoices):
        M = "M", "Masculin"
        F = "F", "Féminin"

    class Statut(models.TextChoices):
        ACTIF = "actif", "Actif"
        TRANSFERE = "transfere", "Transféré"
        DIPLOME = "diplome", "Diplômé"
        ABANDON = "abandon", "Abandon"

    utilisateur = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="eleve"
    )
    matricule = models.CharField(max_length=20, unique=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    date_naissance = models.DateField()
    sexe = models.CharField(max_length=1, choices=Sexe.choices)
    adresse = models.TextField(blank=True)
    classe = models.ForeignKey(
        "scolarite.Classe", on_delete=models.SET_NULL, null=True, blank=True, related_name="eleves"
    )
    date_inscription = models.DateField(auto_now_add=True)
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.ACTIF)

    class Meta:
        ordering = ["nom", "prenom"]

    def __str__(self):
        return f"{self.nom} {self.prenom} ({self.matricule})"


class Parent(models.Model):
    utilisateur = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="parent"
    )
    eleves = models.ManyToManyField(Eleve, related_name="parents", blank=True)
    telephone = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return self.utilisateur.get_full_name() or self.utilisateur.username


class Absence(models.Model):
    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name="absences")
    date = models.DateField()
    justifiee = models.BooleanField(default=False)
    motif = models.TextField(blank=True)

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"{self.eleve} - {self.date}"

from django.conf import settings
from django.db import models


class Enseignant(models.Model):
    utilisateur = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="enseignant"
    )
    matricule = models.CharField(max_length=20, unique=True)
    matieres = models.ManyToManyField("scolarite.Matiere", related_name="enseignants", blank=True)
    classes = models.ManyToManyField("scolarite.Classe", related_name="enseignants", blank=True)

    class Meta:
        ordering = ["matricule"]

    def __str__(self):
        return f"{self.utilisateur.get_full_name() or self.utilisateur.username} ({self.matricule})"

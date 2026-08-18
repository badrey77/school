from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class Enseignant(models.Model):
    utilisateur = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="enseignant",
        verbose_name=_("utilisateur"),
    )
    matricule = models.CharField(max_length=20, unique=True, verbose_name=_("matricule"))
    matieres = models.ManyToManyField(
        "scolarite.Matiere", related_name="enseignants", blank=True, verbose_name=_("matières")
    )
    classes = models.ManyToManyField(
        "scolarite.Classe", related_name="enseignants", blank=True, verbose_name=_("classes")
    )

    class Meta:
        ordering = ["matricule"]
        verbose_name = _("enseignant")
        verbose_name_plural = _("enseignants")

    def __str__(self):
        return f"{self.utilisateur.get_full_name() or self.utilisateur.username} ({self.matricule})"

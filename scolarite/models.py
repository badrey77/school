from django.db import models
from django.utils.translation import gettext_lazy as _


class Classe(models.Model):
    class Niveau(models.TextChoices):
        COLLEGE = "College", _("Collège")
        LYCEE = "Lycee", _("Lycée")

    nom = models.CharField(max_length=50, verbose_name=_("nom"))
    niveau = models.CharField(max_length=20, choices=Niveau.choices, verbose_name=_("niveau"))
    annee_scolaire = models.CharField(
        max_length=9, help_text=_('ex: "2025-2026"'), verbose_name=_("année scolaire")
    )

    class Meta:
        ordering = ["annee_scolaire", "niveau", "nom"]
        unique_together = ("nom", "annee_scolaire")
        verbose_name = _("classe")
        verbose_name_plural = _("classes")

    def __str__(self):
        return f"{self.nom} ({self.annee_scolaire})"


class Matiere(models.Model):
    nom = models.CharField(max_length=100, verbose_name=_("nom"))
    coefficient = models.PositiveIntegerField(default=1, verbose_name=_("coefficient"))

    class Meta:
        ordering = ["nom"]
        verbose_name = _("matière")
        verbose_name_plural = _("matières")

    def __str__(self):
        return self.nom


class EmploiDuTemps(models.Model):
    class Jour(models.TextChoices):
        LUNDI = "lundi", _("Lundi")
        MARDI = "mardi", _("Mardi")
        MERCREDI = "mercredi", _("Mercredi")
        JEUDI = "jeudi", _("Jeudi")
        VENDREDI = "vendredi", _("Vendredi")
        SAMEDI = "samedi", _("Samedi")

    classe = models.ForeignKey(
        Classe, on_delete=models.CASCADE, related_name="emplois_du_temps", verbose_name=_("classe")
    )
    matiere = models.ForeignKey(
        Matiere, on_delete=models.CASCADE, related_name="emplois_du_temps", verbose_name=_("matière")
    )
    enseignant = models.ForeignKey(
        "personnel.Enseignant", on_delete=models.CASCADE, related_name="emplois_du_temps",
        verbose_name=_("enseignant"),
    )
    jour = models.CharField(max_length=10, choices=Jour.choices, verbose_name=_("jour"))
    heure_debut = models.TimeField(verbose_name=_("heure de début"))
    heure_fin = models.TimeField(verbose_name=_("heure de fin"))

    class Meta:
        ordering = ["jour", "heure_debut"]
        verbose_name = _("créneau d'emploi du temps")
        verbose_name_plural = _("emplois du temps")

    def __str__(self):
        return f"{self.classe} - {self.matiere} ({self.get_jour_display()} {self.heure_debut:%H:%M})"

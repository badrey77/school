from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext_lazy as _


class AnneeScolaire(models.Model):
    libelle = models.CharField(
        max_length=9, unique=True, help_text=_('ex: "2026-2027"'), verbose_name=_("libellé")
    )
    date_debut = models.DateField(verbose_name=_("date de début"))
    date_fin = models.DateField(verbose_name=_("date de fin"))
    est_active = models.BooleanField(default=False, verbose_name=_("année active"))

    class Meta:
        ordering = ["-date_debut"]
        verbose_name = _("année scolaire")
        verbose_name_plural = _("années scolaires")

    def __str__(self):
        return self.libelle

    def clean(self):
        if self.date_debut and self.date_fin and self.date_fin <= self.date_debut:
            raise ValidationError(_("La date de fin doit être postérieure à la date de début."))

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.est_active:
            AnneeScolaire.objects.exclude(pk=self.pk).update(est_active=False)

    @classmethod
    def actuelle(cls):
        return cls.objects.filter(est_active=True).first()


class Classe(models.Model):
    class Niveau(models.TextChoices):
        COLLEGE = "College", _("Collège")
        LYCEE = "Lycee", _("Lycée")

    nom = models.CharField(max_length=50, verbose_name=_("nom"))
    niveau = models.CharField(max_length=20, choices=Niveau.choices, verbose_name=_("niveau"))
    annee_scolaire = models.ForeignKey(
        AnneeScolaire, on_delete=models.PROTECT, related_name="classes",
        verbose_name=_("année scolaire"),
    )

    class Meta:
        ordering = ["-annee_scolaire__date_debut", "niveau", "nom"]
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

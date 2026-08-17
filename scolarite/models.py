from django.db import models


class Classe(models.Model):
    class Niveau(models.TextChoices):
        COLLEGE = "College", "Collège"
        LYCEE = "Lycee", "Lycée"

    nom = models.CharField(max_length=50)
    niveau = models.CharField(max_length=20, choices=Niveau.choices)
    annee_scolaire = models.CharField(max_length=9, help_text='ex: "2025-2026"')

    class Meta:
        ordering = ["annee_scolaire", "niveau", "nom"]
        unique_together = ("nom", "annee_scolaire")

    def __str__(self):
        return f"{self.nom} ({self.annee_scolaire})"


class Matiere(models.Model):
    nom = models.CharField(max_length=100)
    coefficient = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["nom"]

    def __str__(self):
        return self.nom


class EmploiDuTemps(models.Model):
    class Jour(models.TextChoices):
        LUNDI = "lundi", "Lundi"
        MARDI = "mardi", "Mardi"
        MERCREDI = "mercredi", "Mercredi"
        JEUDI = "jeudi", "Jeudi"
        VENDREDI = "vendredi", "Vendredi"
        SAMEDI = "samedi", "Samedi"

    classe = models.ForeignKey(Classe, on_delete=models.CASCADE, related_name="emplois_du_temps")
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name="emplois_du_temps")
    enseignant = models.ForeignKey(
        "personnel.Enseignant", on_delete=models.CASCADE, related_name="emplois_du_temps"
    )
    jour = models.CharField(max_length=10, choices=Jour.choices)
    heure_debut = models.TimeField()
    heure_fin = models.TimeField()

    class Meta:
        ordering = ["jour", "heure_debut"]

    def __str__(self):
        return f"{self.classe} - {self.matiere} ({self.get_jour_display()} {self.heure_debut:%H:%M})"

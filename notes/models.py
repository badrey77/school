from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Evaluation(models.Model):
    class Type(models.TextChoices):
        DEVOIR = "devoir", "Devoir"
        CONTROLE = "controle", "Contrôle"
        EXAMEN = "examen", "Examen"

    class Trimestre(models.TextChoices):
        T1 = "T1", "Trimestre 1"
        T2 = "T2", "Trimestre 2"
        T3 = "T3", "Trimestre 3"

    matiere = models.ForeignKey(
        "scolarite.Matiere", on_delete=models.CASCADE, related_name="evaluations"
    )
    classe = models.ForeignKey(
        "scolarite.Classe", on_delete=models.CASCADE, related_name="evaluations"
    )
    type = models.CharField(max_length=20, choices=Type.choices)
    date = models.DateField()
    trimestre = models.CharField(max_length=2, choices=Trimestre.choices)

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"{self.matiere} - {self.get_type_display()} ({self.classe}, {self.trimestre})"


class Note(models.Model):
    eleve = models.ForeignKey("eleves.Eleve", on_delete=models.CASCADE, related_name="notes")
    evaluation = models.ForeignKey(Evaluation, on_delete=models.CASCADE, related_name="notes")
    valeur = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0")), MaxValueValidator(Decimal("20"))],
        help_text="Note sur 20",
    )
    date_saisie = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("eleve", "evaluation")
        ordering = ["-date_saisie"]

    def __str__(self):
        return f"{self.eleve} - {self.evaluation}: {self.valeur}/20"


def calculer_bulletin(eleve, trimestre):
    """Calcule le bulletin d'un élève pour un trimestre donné.

    Retourne un dict avec le détail par matière (moyenne pondérée par
    coefficient) et la moyenne générale pondérée.
    """
    notes = (
        Note.objects.filter(eleve=eleve, evaluation__trimestre=trimestre)
        .select_related("evaluation", "evaluation__matiere")
    )

    par_matiere = {}
    for note in notes:
        matiere = note.evaluation.matiere
        par_matiere.setdefault(matiere, []).append(note.valeur)

    lignes = []
    total_pondere = Decimal("0")
    total_coefficients = 0
    for matiere, valeurs in par_matiere.items():
        moyenne_matiere = sum(valeurs) / len(valeurs)
        lignes.append(
            {
                "matiere": matiere,
                "moyenne": moyenne_matiere,
                "coefficient": matiere.coefficient,
                "nb_notes": len(valeurs),
            }
        )
        total_pondere += moyenne_matiere * matiere.coefficient
        total_coefficients += matiere.coefficient

    moyenne_generale = (total_pondere / total_coefficients) if total_coefficients else None

    return {
        "eleve": eleve,
        "trimestre": trimestre,
        "lignes": sorted(lignes, key=lambda l: l["matiere"].nom),
        "moyenne_generale": moyenne_generale,
    }

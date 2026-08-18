import datetime
import random

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from eleves.models import Absence, Eleve, Parent
from notes.models import Evaluation, Note
from personnel.models import Enseignant
from scolarite.models import AnneeScolaire, Classe, EmploiDuTemps, Matiere

Utilisateur = get_user_model()


class Command(BaseCommand):
    help = "Crée un jeu de données de démonstration (admin, enseignants, élèves, parent, notes)."

    @transaction.atomic
    def handle(self, *args, **options):
        if not Utilisateur.objects.filter(username="admin").exists():
            Utilisateur.objects.create_superuser(
                username="admin", email="admin@ecole.local", password="admin1234",
                role=Utilisateur.Role.ADMIN, first_name="Alex", last_name="Dupont",
            )
            self.stdout.write(self.style.SUCCESS("Superutilisateur 'admin' créé (mot de passe: admin1234)"))

        annee_courante, _ = AnneeScolaire.objects.get_or_create(
            libelle="2025-2026",
            defaults={
                "date_debut": datetime.date(2025, 9, 1),
                "date_fin": datetime.date(2026, 8, 31),
                "est_active": True,
            },
        )
        annee_prochaine, _ = AnneeScolaire.objects.get_or_create(
            libelle="2026-2027",
            defaults={
                "date_debut": datetime.date(2026, 9, 1),
                "date_fin": datetime.date(2027, 8, 31),
                "est_active": False,
            },
        )
        self.stdout.write(self.style.SUCCESS(
            f"Années scolaires prêtes : {annee_courante} (active), {annee_prochaine} (à venir)"
        ))

        classe_a, _ = Classe.objects.get_or_create(
            nom="3ème A", niveau=Classe.Niveau.COLLEGE, annee_scolaire=annee_courante
        )
        classe_b, _ = Classe.objects.get_or_create(
            nom="2nde B", niveau=Classe.Niveau.LYCEE, annee_scolaire=annee_courante
        )
        # Classe déjà préparée pour la rentrée de septembre, avant l'activation de l'année.
        Classe.objects.get_or_create(
            nom="3ème A", niveau=Classe.Niveau.COLLEGE, annee_scolaire=annee_prochaine
        )

        maths, _ = Matiere.objects.get_or_create(nom="Mathématiques", defaults={"coefficient": 4})
        francais, _ = Matiere.objects.get_or_create(nom="Français", defaults={"coefficient": 3})
        histoire, _ = Matiere.objects.get_or_create(nom="Histoire-Géographie", defaults={"coefficient": 2})

        if not Utilisateur.objects.filter(username="prof.martin").exists():
            u = Utilisateur.objects.create_user(
                username="prof.martin", password="prof1234", role=Utilisateur.Role.ENSEIGNANT,
                first_name="Claire", last_name="Martin", email="martin@ecole.local",
            )
            enseignant = Enseignant.objects.create(utilisateur=u, matricule="ENS-001")
            enseignant.matieres.set([maths, francais])
            enseignant.classes.set([classe_a, classe_b])
            self.stdout.write(self.style.SUCCESS("Enseignant 'prof.martin' créé (mot de passe: prof1234)"))
        else:
            enseignant = Enseignant.objects.get(utilisateur__username="prof.martin")

        EmploiDuTemps.objects.get_or_create(
            classe=classe_a, matiere=maths, enseignant=enseignant,
            jour=EmploiDuTemps.Jour.LUNDI,
            heure_debut=datetime.time(8, 0), heure_fin=datetime.time(9, 0),
        )
        EmploiDuTemps.objects.get_or_create(
            classe=classe_a, matiere=francais, enseignant=enseignant,
            jour=EmploiDuTemps.Jour.MARDI,
            heure_debut=datetime.time(10, 0), heure_fin=datetime.time(11, 0),
        )

        eleves_crees = []
        noms = [("Nadia", "Benali"), ("Yanis", "Traore"), ("Emma", "Lefevre"), ("Lucas", "Moreau")]
        for i, (prenom, nom) in enumerate(noms, start=1):
            username = f"eleve.{prenom.lower()}"
            if Utilisateur.objects.filter(username=username).exists():
                eleves_crees.append(Eleve.objects.get(utilisateur__username=username))
                continue
            u = Utilisateur.objects.create_user(
                username=username, password="eleve1234", role=Utilisateur.Role.ELEVE,
                first_name=prenom, last_name=nom, email=f"{username}@ecole.local",
            )
            eleve = Eleve.objects.create(
                utilisateur=u,
                matricule=f"ELV-{i:03d}",
                nom=nom,
                prenom=prenom,
                date_naissance=datetime.date(2011, 3, i + 1),
                sexe=Eleve.Sexe.F if i % 2 == 0 else Eleve.Sexe.M,
                classe=classe_a,
                statut=Eleve.Statut.ACTIF,
            )
            eleves_crees.append(eleve)
        self.stdout.write(self.style.SUCCESS(f"{len(eleves_crees)} élèves créés (mot de passe: eleve1234)"))

        if not Utilisateur.objects.filter(username="parent.benali").exists():
            u = Utilisateur.objects.create_user(
                username="parent.benali", password="parent1234", role=Utilisateur.Role.PARENT,
                first_name="Karim", last_name="Benali", email="parent.benali@ecole.local",
            )
            parent = Parent.objects.create(utilisateur=u, telephone="0600000000")
            parent.eleves.add(eleves_crees[0])
            self.stdout.write(self.style.SUCCESS("Parent 'parent.benali' créé (mot de passe: parent1234)"))

        evaluation, _ = Evaluation.objects.get_or_create(
            matiere=maths, classe=classe_a, type=Evaluation.Type.CONTROLE,
            date=datetime.date(2025, 10, 15), trimestre=Evaluation.Trimestre.T1,
        )
        evaluation2, _ = Evaluation.objects.get_or_create(
            matiere=francais, classe=classe_a, type=Evaluation.Type.DEVOIR,
            date=datetime.date(2025, 10, 20), trimestre=Evaluation.Trimestre.T1,
        )
        Evaluation.objects.get_or_create(
            matiere=histoire, classe=classe_a, type=Evaluation.Type.EXAMEN,
            date=datetime.date(2025, 12, 5), trimestre=Evaluation.Trimestre.T1,
        )

        random.seed(42)
        for eleve in eleves_crees:
            for ev in (evaluation, evaluation2):
                Note.objects.get_or_create(
                    eleve=eleve, evaluation=ev,
                    defaults={"valeur": round(random.uniform(8, 19), 2)},
                )
            Absence.objects.get_or_create(
                eleve=eleve, date=datetime.date(2025, 10, 10),
                defaults={"justifiee": random.choice([True, False])},
            )

        self.stdout.write(self.style.SUCCESS("Jeu de données de démonstration prêt."))

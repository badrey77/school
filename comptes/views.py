from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.db.models import Avg, Count
from django.shortcuts import render

from eleves.models import Absence, Eleve
from notes.models import Evaluation, Note, calculer_bulletin
from personnel.models import Enseignant
from scolarite.models import Classe

from .forms import ConnexionForm

Utilisateur = get_user_model()


class ConnexionView(LoginView):
    template_name = "comptes/connexion.html"
    authentication_form = ConnexionForm
    redirect_authenticated_user = True


class DeconnexionView(LogoutView):
    pass


@login_required
def tableau_de_bord(request):
    user = request.user
    context = {"role": user.role}

    if user.is_superuser or user.role == Utilisateur.Role.ADMIN:
        context.update(
            {
                "nb_eleves": Eleve.objects.filter(statut=Eleve.Statut.ACTIF).count(),
                "nb_enseignants": Enseignant.objects.count(),
                "nb_classes": Classe.objects.count(),
                "dernieres_absences": Absence.objects.select_related("eleve")[:10],
            }
        )
        return render(request, "comptes/tableau_bord_admin.html", context)

    if user.role == Utilisateur.Role.ENSEIGNANT:
        enseignant = getattr(user, "enseignant", None)
        if enseignant:
            context.update(
                {
                    "enseignant": enseignant,
                    "classes": enseignant.classes.all(),
                    "evaluations_recentes": Evaluation.objects.filter(
                        matiere__in=enseignant.matieres.all(), classe__in=enseignant.classes.all()
                    )[:10],
                }
            )
        return render(request, "comptes/tableau_bord_enseignant.html", context)

    if user.role == Utilisateur.Role.ELEVE:
        eleve = getattr(user, "eleve", None)
        if eleve:
            moyennes = []
            for trimestre in ["T1", "T2", "T3"]:
                bulletin = calculer_bulletin(eleve, trimestre)
                if bulletin["moyenne_generale"] is not None:
                    moyennes.append((trimestre, bulletin["moyenne_generale"]))
            context.update(
                {
                    "eleve": eleve,
                    "notes_recentes": Note.objects.filter(eleve=eleve).select_related(
                        "evaluation", "evaluation__matiere"
                    )[:10],
                    "absences": Absence.objects.filter(eleve=eleve)[:10],
                    "moyennes": moyennes,
                }
            )
        return render(request, "comptes/tableau_bord_eleve.html", context)

    if user.role == Utilisateur.Role.PARENT:
        parent = getattr(user, "parent", None)
        enfants = []
        if parent:
            for eleve in parent.eleves.all():
                bulletin_t1 = calculer_bulletin(eleve, "T1")
                enfants.append(
                    {
                        "eleve": eleve,
                        "absences": Absence.objects.filter(eleve=eleve).count(),
                        "moyenne_t1": bulletin_t1["moyenne_generale"],
                    }
                )
        context.update({"parent": parent, "enfants": enfants})
        return render(request, "comptes/tableau_bord_parent.html", context)

    return render(request, "comptes/tableau_bord_admin.html", context)

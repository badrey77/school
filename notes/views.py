from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _

from comptes.decorators import enseignant_required
from eleves.models import Eleve

from .forms import EvaluationForm
from .models import Evaluation, Note, calculer_bulletin
from .pdf import generer_bulletin_pdf


def _enseignant_de(request):
    """Renvoie l'objet Enseignant de l'utilisateur courant, ou None (admin)."""
    if request.user.is_superuser or request.user.role == "admin":
        return None
    return getattr(request.user, "enseignant", None)


@enseignant_required
def liste_evaluations(request):
    enseignant = _enseignant_de(request)
    evaluations = Evaluation.objects.select_related("matiere", "classe")
    if enseignant is not None:
        evaluations = evaluations.filter(
            matiere__in=enseignant.matieres.all(), classe__in=enseignant.classes.all()
        )
    return render(request, "notes/liste_evaluations.html", {"evaluations": evaluations})


@enseignant_required
def ajouter_evaluation(request):
    enseignant = _enseignant_de(request)
    if request.method == "POST":
        form = EvaluationForm(request.POST, enseignant=enseignant)
        if form.is_valid():
            evaluation = form.save()
            messages.success(request, _("Évaluation créée avec succès."))
            return redirect("notes:saisir_notes", evaluation_id=evaluation.pk)
    else:
        form = EvaluationForm(enseignant=enseignant)
    return render(request, "notes/formulaire_evaluation.html", {"form": form})


@enseignant_required
def saisir_notes(request, evaluation_id):
    evaluation = get_object_or_404(
        Evaluation.objects.select_related("matiere", "classe"), pk=evaluation_id
    )
    enseignant = _enseignant_de(request)
    if enseignant is not None and (
        evaluation.matiere not in enseignant.matieres.all()
        or evaluation.classe not in enseignant.classes.all()
    ):
        raise PermissionDenied(_("Vous n'êtes pas assigné à cette classe/matière."))

    eleves = Eleve.objects.filter(classe=evaluation.classe, statut=Eleve.Statut.ACTIF).order_by(
        "nom", "prenom"
    )
    notes_existantes = {
        note.eleve_id: note for note in Note.objects.filter(evaluation=evaluation)
    }

    if request.method == "POST":
        erreurs = []
        for eleve in eleves:
            champ = f"note_{eleve.pk}"
            valeur_brute = request.POST.get(champ, "").strip()
            if valeur_brute == "":
                if eleve.pk in notes_existantes:
                    notes_existantes[eleve.pk].delete()
                continue
            try:
                valeur = Decimal(valeur_brute.replace(",", "."))
                if valeur < 0 or valeur > 20:
                    raise InvalidOperation
            except InvalidOperation:
                erreurs.append(_("Note invalide pour %(eleve)s.") % {"eleve": eleve})
                continue
            Note.objects.update_or_create(
                eleve=eleve, evaluation=evaluation, defaults={"valeur": valeur}
            )
        if erreurs:
            for erreur in erreurs:
                messages.error(request, erreur)
        else:
            messages.success(request, _("Notes enregistrées avec succès."))
            return redirect("notes:liste_evaluations")

    lignes = [
        {"eleve": eleve, "note": notes_existantes.get(eleve.pk)} for eleve in eleves
    ]
    return render(
        request, "notes/saisir_notes.html", {"evaluation": evaluation, "lignes": lignes}
    )


@login_required
def bulletin_pdf(request, eleve_id, trimestre):
    eleve = get_object_or_404(Eleve, pk=eleve_id)
    user = request.user
    est_autorise = (
        user.is_superuser
        or user.role == "admin"
        or (user.role == "eleve" and getattr(user, "eleve", None) == eleve)
        or (user.role == "parent" and getattr(user, "parent", None) and eleve in user.parent.eleves.all())
        or (
            user.role == "enseignant"
            and getattr(user, "enseignant", None)
            and eleve.classe in user.enseignant.classes.all()
        )
    )
    if not est_autorise:
        raise PermissionDenied

    if trimestre not in dict(Evaluation.Trimestre.choices):
        raise PermissionDenied(_("Trimestre invalide."))

    bulletin = calculer_bulletin(eleve, trimestre)
    buffer = generer_bulletin_pdf(bulletin)
    response = HttpResponse(buffer, content_type="application/pdf")
    response["Content-Disposition"] = (
        f'attachment; filename="bulletin_{eleve.matricule}_{trimestre}.pdf"'
    )
    return response

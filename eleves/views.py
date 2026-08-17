from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _

from comptes.decorators import admin_required
from notes.models import calculer_bulletin

from .forms import AbsenceForm, EleveForm
from .models import Absence, Eleve


@admin_required
def liste_eleves(request):
    eleves = Eleve.objects.select_related("classe").all()
    classe_id = request.GET.get("classe")
    q = request.GET.get("q")
    if classe_id:
        eleves = eleves.filter(classe_id=classe_id)
    if q:
        eleves = eleves.filter(nom__icontains=q) | eleves.filter(prenom__icontains=q) | eleves.filter(
            matricule__icontains=q
        )
    return render(request, "eleves/liste.html", {"eleves": eleves})


@login_required
def detail_eleve(request, pk):
    eleve = get_object_or_404(Eleve, pk=pk)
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

    bulletins = {t: calculer_bulletin(eleve, t) for t in ["T1", "T2", "T3"]}
    absences = eleve.absences.all()
    return render(
        request,
        "eleves/detail.html",
        {"eleve": eleve, "bulletins": bulletins, "absences": absences},
    )


@admin_required
def ajouter_eleve(request):
    if request.method == "POST":
        form = EleveForm(request.POST)
        if form.is_valid():
            eleve = form.save()
            messages.success(request, _("Élève %(eleve)s ajouté avec succès.") % {"eleve": eleve})
            return redirect("eleves:liste")
    else:
        form = EleveForm()
    return render(request, "eleves/formulaire.html", {"form": form, "titre": _("Ajouter un élève")})


@admin_required
def modifier_eleve(request, pk):
    eleve = get_object_or_404(Eleve, pk=pk)
    if request.method == "POST":
        form = EleveForm(request.POST, instance=eleve)
        if form.is_valid():
            form.save()
            messages.success(request, _("Élève modifié avec succès."))
            return redirect("eleves:liste")
    else:
        form = EleveForm(instance=eleve)
    return render(request, "eleves/formulaire.html", {"form": form, "titre": _("Modifier l'élève")})


@admin_required
def supprimer_eleve(request, pk):
    eleve = get_object_or_404(Eleve, pk=pk)
    if request.method == "POST":
        eleve.utilisateur.delete()
        messages.success(request, _("Élève supprimé."))
        return redirect("eleves:liste")
    return render(request, "eleves/confirmer_suppression.html", {"eleve": eleve})


@login_required
def liste_absences(request):
    user = request.user
    absences = Absence.objects.select_related("eleve")
    if user.role == "eleve" and getattr(user, "eleve", None):
        absences = absences.filter(eleve=user.eleve)
    elif user.role == "parent" and getattr(user, "parent", None):
        absences = absences.filter(eleve__in=user.parent.eleves.all())
    elif user.role == "enseignant" and getattr(user, "enseignant", None):
        absences = absences.filter(eleve__classe__in=user.enseignant.classes.all())
    elif not (user.is_superuser or user.role == "admin"):
        raise PermissionDenied
    return render(request, "eleves/liste_absences.html", {"absences": absences})


@login_required
def ajouter_absence(request):
    user = request.user
    if not (user.is_superuser or user.role in ("admin", "enseignant")):
        raise PermissionDenied
    if request.method == "POST":
        form = AbsenceForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, _("Absence enregistrée."))
            return redirect("eleves:liste_absences")
    else:
        form = AbsenceForm()
    return render(request, "eleves/formulaire_absence.html", {"form": form})

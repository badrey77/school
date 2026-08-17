from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _

from comptes.decorators import admin_required

from .forms import ClasseForm, EmploiDuTempsForm, MatiereForm
from .models import Classe, EmploiDuTemps, Matiere


@admin_required
def liste_classes(request):
    return render(request, "scolarite/liste_classes.html", {"classes": Classe.objects.all()})


@admin_required
def ajouter_classe(request):
    if request.method == "POST":
        form = ClasseForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, _("Classe ajoutée avec succès."))
            return redirect("scolarite:liste_classes")
    else:
        form = ClasseForm()
    return render(request, "scolarite/formulaire.html", {"form": form, "titre": _("Ajouter une classe")})


@admin_required
def modifier_classe(request, pk):
    classe = get_object_or_404(Classe, pk=pk)
    if request.method == "POST":
        form = ClasseForm(request.POST, instance=classe)
        if form.is_valid():
            form.save()
            messages.success(request, _("Classe modifiée avec succès."))
            return redirect("scolarite:liste_classes")
    else:
        form = ClasseForm(instance=classe)
    return render(request, "scolarite/formulaire.html", {"form": form, "titre": _("Modifier la classe")})


@admin_required
def supprimer_classe(request, pk):
    classe = get_object_or_404(Classe, pk=pk)
    if request.method == "POST":
        classe.delete()
        messages.success(request, _("Classe supprimée."))
        return redirect("scolarite:liste_classes")
    return render(request, "scolarite/confirmer_suppression.html", {"objet": classe, "type": _("classe")})


@admin_required
def liste_matieres(request):
    return render(request, "scolarite/liste_matieres.html", {"matieres": Matiere.objects.all()})


@admin_required
def ajouter_matiere(request):
    if request.method == "POST":
        form = MatiereForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, _("Matière ajoutée avec succès."))
            return redirect("scolarite:liste_matieres")
    else:
        form = MatiereForm()
    return render(request, "scolarite/formulaire.html", {"form": form, "titre": _("Ajouter une matière")})


@admin_required
def modifier_matiere(request, pk):
    matiere = get_object_or_404(Matiere, pk=pk)
    if request.method == "POST":
        form = MatiereForm(request.POST, instance=matiere)
        if form.is_valid():
            form.save()
            messages.success(request, _("Matière modifiée avec succès."))
            return redirect("scolarite:liste_matieres")
    else:
        form = MatiereForm(instance=matiere)
    return render(request, "scolarite/formulaire.html", {"form": form, "titre": _("Modifier la matière")})


@admin_required
def supprimer_matiere(request, pk):
    matiere = get_object_or_404(Matiere, pk=pk)
    if request.method == "POST":
        matiere.delete()
        messages.success(request, _("Matière supprimée."))
        return redirect("scolarite:liste_matieres")
    return render(
        request, "scolarite/confirmer_suppression.html", {"objet": matiere, "type": _("matière")}
    )


@admin_required
def liste_emplois(request):
    return render(
        request,
        "scolarite/liste_emplois.html",
        {"emplois": EmploiDuTemps.objects.select_related("classe", "matiere", "enseignant")},
    )


@admin_required
def ajouter_emploi(request):
    if request.method == "POST":
        form = EmploiDuTempsForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, _("Créneau ajouté avec succès."))
            return redirect("scolarite:liste_emplois")
    else:
        form = EmploiDuTempsForm()
    return render(request, "scolarite/formulaire.html", {"form": form, "titre": _("Ajouter un créneau")})


@admin_required
def supprimer_emploi(request, pk):
    emploi = get_object_or_404(EmploiDuTemps, pk=pk)
    if request.method == "POST":
        emploi.delete()
        messages.success(request, _("Créneau supprimé."))
        return redirect("scolarite:liste_emplois")
    return render(
        request, "scolarite/confirmer_suppression.html", {"objet": emploi, "type": _("créneau")}
    )

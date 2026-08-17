from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _

from comptes.decorators import admin_required

from .forms import EnseignantForm
from .models import Enseignant


@admin_required
def liste_enseignants(request):
    enseignants = Enseignant.objects.select_related("utilisateur").prefetch_related("matieres", "classes")
    return render(request, "personnel/liste.html", {"enseignants": enseignants})


@admin_required
def ajouter_enseignant(request):
    if request.method == "POST":
        form = EnseignantForm(request.POST)
        if form.is_valid():
            enseignant = form.save()
            messages.success(
                request, _("Enseignant %(enseignant)s ajouté avec succès.") % {"enseignant": enseignant}
            )
            return redirect("personnel:liste")
    else:
        form = EnseignantForm()
    return render(
        request, "personnel/formulaire.html", {"form": form, "titre": _("Ajouter un enseignant")}
    )


@admin_required
def modifier_enseignant(request, pk):
    enseignant = get_object_or_404(Enseignant, pk=pk)
    if request.method == "POST":
        form = EnseignantForm(request.POST, instance=enseignant)
        if form.is_valid():
            form.save()
            messages.success(request, _("Enseignant modifié avec succès."))
            return redirect("personnel:liste")
    else:
        form = EnseignantForm(instance=enseignant)
    return render(
        request, "personnel/formulaire.html", {"form": form, "titre": _("Modifier l'enseignant")}
    )


@admin_required
def supprimer_enseignant(request, pk):
    enseignant = get_object_or_404(Enseignant, pk=pk)
    if request.method == "POST":
        enseignant.utilisateur.delete()
        messages.success(request, _("Enseignant supprimé."))
        return redirect("personnel:liste")
    return render(request, "personnel/confirmer_suppression.html", {"enseignant": enseignant})

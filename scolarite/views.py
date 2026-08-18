from django.contrib import messages
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _

from comptes.decorators import admin_required

from .forms import AnneeScolaireForm, ClasseForm, EmploiDuTempsForm, MatiereForm
from .models import AnneeScolaire, Classe, EmploiDuTemps, Matiere


def _annee_selectionnee(request):
    """Année scolaire choisie via ?annee=<id>, sinon l'année active, sinon la plus récente."""
    annee_id = request.GET.get("annee")
    if annee_id:
        return AnneeScolaire.objects.filter(pk=annee_id).first()
    return AnneeScolaire.actuelle() or AnneeScolaire.objects.first()


@admin_required
def liste_annees(request):
    return render(request, "scolarite/liste_annees.html", {"annees": AnneeScolaire.objects.all()})


@admin_required
def ajouter_annee(request):
    if request.method == "POST":
        form = AnneeScolaireForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, _("Année scolaire ajoutée avec succès."))
            return redirect("scolarite:liste_annees")
    else:
        form = AnneeScolaireForm()
    return render(
        request, "scolarite/formulaire.html", {"form": form, "titre": _("Ajouter une année scolaire")}
    )


@admin_required
def modifier_annee(request, pk):
    annee = get_object_or_404(AnneeScolaire, pk=pk)
    if request.method == "POST":
        form = AnneeScolaireForm(request.POST, instance=annee)
        if form.is_valid():
            form.save()
            messages.success(request, _("Année scolaire modifiée avec succès."))
            return redirect("scolarite:liste_annees")
    else:
        form = AnneeScolaireForm(instance=annee)
    return render(
        request, "scolarite/formulaire.html", {"form": form, "titre": _("Modifier l'année scolaire")}
    )


@admin_required
def activer_annee(request, pk):
    annee = get_object_or_404(AnneeScolaire, pk=pk)
    if request.method == "POST":
        annee.est_active = True
        annee.save()
        messages.success(
            request, _("L'année scolaire %(annee)s est maintenant active.") % {"annee": annee}
        )
    return redirect("scolarite:liste_annees")


@admin_required
def supprimer_annee(request, pk):
    annee = get_object_or_404(AnneeScolaire, pk=pk)
    if request.method == "POST":
        try:
            annee.delete()
            messages.success(request, _("Année scolaire supprimée."))
        except ProtectedError:
            messages.error(
                request,
                _(
                    "Impossible de supprimer %(annee)s : des classes lui sont encore rattachées."
                )
                % {"annee": annee},
            )
        return redirect("scolarite:liste_annees")
    return render(request, "scolarite/confirmer_suppression.html", {"objet": annee, "type": _("année scolaire")})


@admin_required
def liste_classes(request):
    annee = _annee_selectionnee(request)
    classes = Classe.objects.filter(annee_scolaire=annee) if annee else Classe.objects.none()
    return render(
        request,
        "scolarite/liste_classes.html",
        {"classes": classes, "annees": AnneeScolaire.objects.all(), "annee_selectionnee": annee},
    )


@admin_required
def ajouter_classe(request):
    annee = _annee_selectionnee(request)
    if request.method == "POST":
        form = ClasseForm(request.POST)
        if form.is_valid():
            classe = form.save()
            messages.success(request, _("Classe ajoutée avec succès."))
            return redirect(f"{reverse('scolarite:liste_classes')}?annee={classe.annee_scolaire_id}")
    else:
        form = ClasseForm(annee_initiale=annee)
    return render(request, "scolarite/formulaire.html", {"form": form, "titre": _("Ajouter une classe")})


@admin_required
def modifier_classe(request, pk):
    classe = get_object_or_404(Classe, pk=pk)
    if request.method == "POST":
        form = ClasseForm(request.POST, instance=classe)
        if form.is_valid():
            form.save()
            messages.success(request, _("Classe modifiée avec succès."))
            return redirect(f"{reverse('scolarite:liste_classes')}?annee={classe.annee_scolaire_id}")
    else:
        form = ClasseForm(instance=classe)
    return render(request, "scolarite/formulaire.html", {"form": form, "titre": _("Modifier la classe")})


@admin_required
def supprimer_classe(request, pk):
    classe = get_object_or_404(Classe, pk=pk)
    if request.method == "POST":
        annee_id = classe.annee_scolaire_id
        classe.delete()
        messages.success(request, _("Classe supprimée."))
        return redirect(f"{reverse('scolarite:liste_classes')}?annee={annee_id}")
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

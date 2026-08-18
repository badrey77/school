from django.urls import path

from . import views

app_name = "scolarite"

urlpatterns = [
    path("annees/", views.liste_annees, name="liste_annees"),
    path("annees/ajouter/", views.ajouter_annee, name="ajouter_annee"),
    path("annees/<int:pk>/modifier/", views.modifier_annee, name="modifier_annee"),
    path("annees/<int:pk>/activer/", views.activer_annee, name="activer_annee"),
    path("annees/<int:pk>/supprimer/", views.supprimer_annee, name="supprimer_annee"),
    path("classes/", views.liste_classes, name="liste_classes"),
    path("classes/ajouter/", views.ajouter_classe, name="ajouter_classe"),
    path("classes/<int:pk>/modifier/", views.modifier_classe, name="modifier_classe"),
    path("classes/<int:pk>/supprimer/", views.supprimer_classe, name="supprimer_classe"),
    path("matieres/", views.liste_matieres, name="liste_matieres"),
    path("matieres/ajouter/", views.ajouter_matiere, name="ajouter_matiere"),
    path("matieres/<int:pk>/modifier/", views.modifier_matiere, name="modifier_matiere"),
    path("matieres/<int:pk>/supprimer/", views.supprimer_matiere, name="supprimer_matiere"),
    path("emplois/", views.liste_emplois, name="liste_emplois"),
    path("emplois/ajouter/", views.ajouter_emploi, name="ajouter_emploi"),
    path("emplois/<int:pk>/supprimer/", views.supprimer_emploi, name="supprimer_emploi"),
]

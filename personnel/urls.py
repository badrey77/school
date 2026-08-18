from django.urls import path

from . import views

app_name = "personnel"

urlpatterns = [
    path("", views.liste_enseignants, name="liste"),
    path("ajouter/", views.ajouter_enseignant, name="ajouter"),
    path("<int:pk>/modifier/", views.modifier_enseignant, name="modifier"),
    path("<int:pk>/supprimer/", views.supprimer_enseignant, name="supprimer"),
]

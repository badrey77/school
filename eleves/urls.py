from django.urls import path

from . import views

app_name = "eleves"

urlpatterns = [
    path("", views.liste_eleves, name="liste"),
    path("ajouter/", views.ajouter_eleve, name="ajouter"),
    path("<int:pk>/", views.detail_eleve, name="detail"),
    path("<int:pk>/modifier/", views.modifier_eleve, name="modifier"),
    path("<int:pk>/supprimer/", views.supprimer_eleve, name="supprimer"),
    path("absences/", views.liste_absences, name="liste_absences"),
    path("absences/ajouter/", views.ajouter_absence, name="ajouter_absence"),
]

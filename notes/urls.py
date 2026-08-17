from django.urls import path

from . import views

app_name = "notes"

urlpatterns = [
    path("evaluations/", views.liste_evaluations, name="liste_evaluations"),
    path("evaluations/ajouter/", views.ajouter_evaluation, name="ajouter_evaluation"),
    path("evaluations/<int:evaluation_id>/saisir/", views.saisir_notes, name="saisir_notes"),
    path("bulletin/<int:eleve_id>/<str:trimestre>/", views.bulletin_pdf, name="bulletin_pdf"),
]

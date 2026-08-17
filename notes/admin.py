from django.contrib import admin

from .models import Evaluation, Note


@admin.register(Evaluation)
class EvaluationAdmin(admin.ModelAdmin):
    list_display = ("matiere", "classe", "type", "date", "trimestre")
    list_filter = ("type", "trimestre", "classe", "matiere")


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ("eleve", "evaluation", "valeur", "date_saisie")
    list_filter = ("evaluation__trimestre", "evaluation__matiere")
    search_fields = ("eleve__nom", "eleve__prenom")

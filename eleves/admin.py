from django.contrib import admin

from .models import Absence, Eleve, Parent


@admin.register(Eleve)
class EleveAdmin(admin.ModelAdmin):
    list_display = ("matricule", "nom", "prenom", "classe", "statut", "date_inscription")
    list_filter = ("statut", "classe", "sexe")
    search_fields = ("matricule", "nom", "prenom")


@admin.register(Parent)
class ParentAdmin(admin.ModelAdmin):
    list_display = ("utilisateur", "telephone")
    filter_horizontal = ("eleves",)


@admin.register(Absence)
class AbsenceAdmin(admin.ModelAdmin):
    list_display = ("eleve", "date", "justifiee")
    list_filter = ("justifiee", "date")
    search_fields = ("eleve__nom", "eleve__prenom")

from django.contrib import admin

from .models import AnneeScolaire, Classe, EmploiDuTemps, Matiere


@admin.register(AnneeScolaire)
class AnneeScolaireAdmin(admin.ModelAdmin):
    list_display = ("libelle", "date_debut", "date_fin", "est_active")
    list_filter = ("est_active",)


@admin.register(Classe)
class ClasseAdmin(admin.ModelAdmin):
    list_display = ("nom", "niveau", "annee_scolaire")
    list_filter = ("niveau", "annee_scolaire")
    search_fields = ("nom",)


@admin.register(Matiere)
class MatiereAdmin(admin.ModelAdmin):
    list_display = ("nom", "coefficient")
    search_fields = ("nom",)


@admin.register(EmploiDuTemps)
class EmploiDuTempsAdmin(admin.ModelAdmin):
    list_display = ("classe", "matiere", "enseignant", "jour", "heure_debut", "heure_fin")
    list_filter = ("jour", "classe")

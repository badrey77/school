from django.contrib import admin

from .models import Enseignant


@admin.register(Enseignant)
class EnseignantAdmin(admin.ModelAdmin):
    list_display = ("matricule", "utilisateur")
    search_fields = ("matricule", "utilisateur__first_name", "utilisateur__last_name")
    filter_horizontal = ("matieres", "classes")

import datetime
import re

from django.db import migrations


def migrer_annees(apps, schema_editor):
    Classe = apps.get_model("scolarite", "Classe")
    AnneeScolaire = apps.get_model("scolarite", "AnneeScolaire")

    aujourdhui = datetime.date.today()
    libelles = Classe.objects.order_by().values_list("annee_scolaire", flat=True).distinct()

    for libelle in libelles:
        if not libelle:
            continue
        match = re.match(r"^(\d{4})-(\d{4})$", libelle)
        if match:
            premiere_annee = int(match.group(1))
        else:
            premiere_annee = aujourdhui.year
        date_debut = datetime.date(premiere_annee, 9, 1)
        date_fin = datetime.date(premiere_annee + 1, 8, 31)
        active = date_debut <= aujourdhui <= date_fin

        annee, _created = AnneeScolaire.objects.get_or_create(
            libelle=libelle,
            defaults={"date_debut": date_debut, "date_fin": date_fin, "est_active": active},
        )
        if active:
            AnneeScolaire.objects.exclude(pk=annee.pk).update(est_active=False)

        Classe.objects.filter(annee_scolaire=libelle).update(annee_scolaire_new=annee)


def revenir(apps, schema_editor):
    Classe = apps.get_model("scolarite", "Classe")
    Classe.objects.update(annee_scolaire_new=None)
    apps.get_model("scolarite", "AnneeScolaire").objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ("scolarite", "0003_anneescolaire"),
    ]

    operations = [
        migrations.RunPython(migrer_annees, revenir),
    ]

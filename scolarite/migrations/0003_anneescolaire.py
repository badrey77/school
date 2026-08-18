import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("scolarite", "0002_alter_classe_options_alter_emploidutemps_options_and_more"),
    ]

    operations = [
        migrations.CreateModel(
            name="AnneeScolaire",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("libelle", models.CharField(help_text='ex: "2026-2027"', max_length=9, unique=True, verbose_name="libellé")),
                ("date_debut", models.DateField(verbose_name="date de début")),
                ("date_fin", models.DateField(verbose_name="date de fin")),
                ("est_active", models.BooleanField(default=False, verbose_name="année active")),
            ],
            options={
                "verbose_name": "année scolaire",
                "verbose_name_plural": "années scolaires",
                "ordering": ["-date_debut"],
            },
        ),
        migrations.AddField(
            model_name="classe",
            name="annee_scolaire_new",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="classes",
                to="scolarite.anneescolaire",
                verbose_name="année scolaire",
            ),
        ),
    ]

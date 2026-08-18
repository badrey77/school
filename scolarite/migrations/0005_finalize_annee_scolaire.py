import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("scolarite", "0004_migrate_annee_scolaire_data"),
    ]

    operations = [
        migrations.AlterUniqueTogether(
            name="classe",
            unique_together=set(),
        ),
        migrations.RemoveField(
            model_name="classe",
            name="annee_scolaire",
        ),
        migrations.RenameField(
            model_name="classe",
            old_name="annee_scolaire_new",
            new_name="annee_scolaire",
        ),
        migrations.AlterField(
            model_name="classe",
            name="annee_scolaire",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="classes",
                to="scolarite.anneescolaire",
                verbose_name="année scolaire",
            ),
        ),
        migrations.AlterUniqueTogether(
            name="classe",
            unique_together={("nom", "annee_scolaire")},
        ),
        migrations.AlterModelOptions(
            name="classe",
            options={
                "ordering": ["-annee_scolaire__date_debut", "niveau", "nom"],
                "verbose_name": "classe",
                "verbose_name_plural": "classes",
            },
        ),
    ]

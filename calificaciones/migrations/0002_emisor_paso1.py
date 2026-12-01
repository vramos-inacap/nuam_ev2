import django.db.models.deletion
from django.db import migrations, models

import calificaciones.validators


class Migration(migrations.Migration):
    """Paso 1: crea la tabla Emisor y deja el RUT antiguo aparte para copiarlo."""

    dependencies = [("calificaciones", "0001_initial")]

    operations = [
        migrations.RemoveIndex(
            model_name="calificaciontributaria",
            name="calificacio_rut_emi_5617e1_idx",
        ),
        migrations.RenameField(
            model_name="calificaciontributaria",
            old_name="rut_emisor",
            new_name="rut_emisor_antiguo",
        ),
        migrations.CreateModel(
            name="Emisor",
            fields=[
                ("rut", models.CharField(max_length=12, primary_key=True, serialize=False,
                                         validators=[calificaciones.validators.validar_rut])),
                ("razon_social", models.CharField(max_length=120)),
            ],
            options={"verbose_name_plural": "emisores", "ordering": ["razon_social"]},
        ),
        migrations.AddField(
            model_name="calificaciontributaria",
            name="emisor",
            field=models.ForeignKey(
                null=True,
                db_column="rut_emisor",
                on_delete=django.db.models.deletion.PROTECT,
                related_name="calificaciones",
                to="calificaciones.emisor",
            ),
        ),
    ]

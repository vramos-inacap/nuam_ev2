import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    """Paso 3: emisor obligatorio, se elimina el RUT antiguo y se exige unicidad."""

    dependencies = [("calificaciones", "0003_emisor_paso2_datos")]

    operations = [
        migrations.AlterField(
            model_name="calificaciontributaria",
            name="emisor",
            field=models.ForeignKey(
                db_column="rut_emisor",
                on_delete=django.db.models.deletion.PROTECT,
                related_name="calificaciones",
                to="calificaciones.emisor",
            ),
        ),
        migrations.RemoveField(model_name="calificaciontributaria", name="rut_emisor_antiguo"),
        migrations.AddConstraint(
            model_name="calificaciontributaria",
            constraint=models.UniqueConstraint(
                fields=("emisor", "periodo_anual"), name="unica_calificacion_emisor_periodo"
            ),
        ),
    ]

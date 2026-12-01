from django.db import migrations

SIN_NOMBRE = "Sin razón social registrada"


def copiar_ruts(apps, schema_editor):
    Emisor = apps.get_model("calificaciones", "Emisor")
    Calificacion = apps.get_model("calificaciones", "CalificacionTributaria")
    for rut in Calificacion.objects.values_list("rut_emisor_antiguo", flat=True).distinct():
        Emisor.objects.get_or_create(rut=rut, defaults={"razon_social": SIN_NOMBRE})
    for cal in Calificacion.objects.all():
        Calificacion.objects.filter(pk=cal.pk).update(emisor_id=cal.rut_emisor_antiguo)


def volver(apps, schema_editor):
    Calificacion = apps.get_model("calificaciones", "CalificacionTributaria")
    for cal in Calificacion.objects.all():
        Calificacion.objects.filter(pk=cal.pk).update(rut_emisor_antiguo=cal.emisor_id)


class Migration(migrations.Migration):
    """Paso 2: copia los RUT existentes a la tabla Emisor sin perder datos."""

    dependencies = [("calificaciones", "0002_emisor_paso1")]
    operations = [migrations.RunPython(copiar_ruts, volver)]

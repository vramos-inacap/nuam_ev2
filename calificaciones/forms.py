from django import forms
from django.conf import settings

from .models import CalificacionTributaria, Emisor
from .validators import normalizar_rut


class EstiloBootstrapMixin:
    def _aplicar_estilo(self):
        for campo in self.fields.values():
            clase = "form-select" if isinstance(campo.widget, forms.Select) else "form-control"
            campo.widget.attrs.setdefault("class", clase)


SIN_RAZON_SOCIAL = "Sin razón social registrada"


class CalificacionForm(EstiloBootstrapMixin, forms.ModelForm):
    rut_emisor = forms.CharField(label="RUT del emisor", max_length=12)
    razon_social = forms.CharField(
        label="Razón social del emisor", max_length=120, required=False,
        help_text="Obligatoria solo si el emisor es nuevo.",
    )

    class Meta:
        model = CalificacionTributaria
        fields = ["periodo_anual", "monto_tributario", "estado"]
        labels = {
            "periodo_anual": "Período anual",
            "monto_tributario": "Monto tributario",
            "estado": "Estado",
        }

    field_order = ["periodo_anual", "rut_emisor", "razon_social", "monto_tributario", "estado"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.initial["rut_emisor"] = self.instance.emisor_id
            self.initial["razon_social"] = self.instance.emisor.razon_social
        self._aplicar_estilo()

    def clean_rut_emisor(self):
        return normalizar_rut(self.cleaned_data["rut_emisor"])

    def clean(self):
        datos = super().clean()
        rut, periodo = datos.get("rut_emisor"), datos.get("periodo_anual")
        if rut and periodo:
            repetida = CalificacionTributaria.objects.filter(emisor_id=rut, periodo_anual=periodo)
            if self.instance.pk:
                repetida = repetida.exclude(pk=self.instance.pk)
            if repetida.exists():
                self.add_error(
                    "periodo_anual",
                    "Ya existe una calificación de este emisor para ese período.",
                )
        return datos

    def save(self, commit=True):
        rut = self.cleaned_data["rut_emisor"]
        nombre = self.cleaned_data.get("razon_social") or ""
        emisor, creado = Emisor.objects.get_or_create(
            rut=rut, defaults={"razon_social": nombre or SIN_RAZON_SOCIAL}
        )
        if not creado and nombre and nombre != emisor.razon_social:
            emisor.razon_social = nombre
            emisor.save(update_fields=["razon_social"])
        self.instance.emisor = emisor
        return super().save(commit)


class CalificacionCrearForm(CalificacionForm):
    tipo_certificado = forms.CharField(
        label="Tipo de certificado", max_length=60, required=False, initial="Calificación"
    )
    observaciones = forms.CharField(
        label="Observaciones del certificado",
        max_length=500,
        required=False,
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    field_order = [
        "periodo_anual", "rut_emisor", "razon_social", "monto_tributario", "estado",
        "tipo_certificado", "observaciones",
    ]

    def clean(self):
        datos = super().clean()
        rut = datos.get("rut_emisor")
        if rut and not datos.get("razon_social") and not Emisor.objects.filter(pk=rut).exists():
            self.add_error("razon_social", "Indica la razón social: este emisor aún no existe.")
        return datos


class FiltroForm(EstiloBootstrapMixin, forms.Form):
    periodo = forms.IntegerField(label="Período", required=False, min_value=2000, max_value=2100)
    rut = forms.CharField(label="RUT", required=False, max_length=12)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._aplicar_estilo()

    def clean_rut(self):
        valor = self.cleaned_data.get("rut")
        return normalizar_rut(valor) if valor else ""


class CargaMasivaForm(EstiloBootstrapMixin, forms.Form):
    archivo = forms.FileField(label="Archivo CSV")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._aplicar_estilo()

    def clean_archivo(self):
        archivo = self.cleaned_data["archivo"]
        if not archivo.name.lower().endswith(".csv"):
            raise forms.ValidationError("Solo se aceptan archivos .csv")
        if archivo.size > settings.CARGA_MASIVA_MAX_BYTES:
            raise forms.ValidationError("El archivo supera el tamaño máximo permitido (1 MB).")
        return archivo

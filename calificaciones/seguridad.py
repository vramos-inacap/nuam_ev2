"""Bloqueo temporal de login tras varios intentos fallidos (fuerza bruta).

Se cuenta por usuario + IP de origen, de modo que un tercero no pueda dejar
fuera a un usuario legítimo desde otra IP. El contador vive en la caché
compartida entre los procesos de Gunicorn y expira solo.
"""
from django.contrib.auth.views import LoginView
from django.core.cache import cache

from .services import obtener_ip, registrar_auditoria

MAX_INTENTOS = 5
BLOQUEO_SEGUNDOS = 15 * 60


def _clave(request):
    usuario = (request.POST.get("username") or "").strip().lower()[:150]
    return f"login-fallos:{usuario}:{obtener_ip(request)}"


class LoginSeguro(LoginView):
    template_name = "cuentas/login.html"

    def post(self, request, *args, **kwargs):
        if cache.get(_clave(request), 0) >= MAX_INTENTOS:
            form = self.get_form()
            context = self.get_context_data(form=form, bloqueado=True)
            return self.render_to_response(context, status=429)
        return super().post(request, *args, **kwargs)

    def form_invalid(self, form):
        clave = _clave(self.request)
        cache.add(clave, 0, BLOQUEO_SEGUNDOS)
        fallos = cache.incr(clave)
        if fallos == MAX_INTENTOS:
            registrar_auditoria(
                self.request,
                f"LOGIN_BLOQUEADO usuario '{self.request.POST.get('username', '')[:50]}' "
                f"tras {MAX_INTENTOS} intentos fallidos",
            )
        return super().form_invalid(form)

    def form_valid(self, form):
        cache.delete(_clave(self.request))
        return super().form_valid(form)

from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect


def perfil_requerido(*tipos):
    """Exige login e que o perfil do usuário seja um dos `tipos` informados."""
    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            perfil = getattr(request.user, 'perfil', None)
            if perfil is None:
                return redirect('sem_perfil')
            if perfil.tipo not in tipos:
                raise PermissionDenied
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.utils.translation import gettext as _


def role_required(*roles):
    """Restrict a view to users whose `.role` is in `roles`."""

    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapped(request, *args, **kwargs):
            if request.user.role not in roles and not request.user.is_superuser:
                raise PermissionDenied(_("Vous n'avez pas les droits pour accéder à cette page."))
            return view_func(request, *args, **kwargs)

        return wrapped

    return decorator


admin_required = role_required("admin")
enseignant_required = role_required("admin", "enseignant")

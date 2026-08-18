from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("i18n/", include("django.conf.urls.i18n")),
    path("", include("comptes.urls")),
    path("eleves/", include("eleves.urls")),
    path("personnel/", include("personnel.urls")),
    path("scolarite/", include("scolarite.urls")),
    path("notes/", include("notes.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

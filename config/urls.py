from django.contrib import admin
from django.urls import include, path

from core.views import health_check

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health_check, name="health"),
    path("users/", include("users.urls")),
    path("catalog/", include("catalog.urls")),
    path("trips/", include("trips.urls")),
]

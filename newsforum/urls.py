from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("core.urls")),
    path("accounts/", include("accounts.urls")),
    path("news/", include("news.urls")),
    path("forum/", include("forum.urls")),
    path("payments/", include("payments.urls")),
]

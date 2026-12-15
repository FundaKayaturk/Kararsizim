from django.conf import settings
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = f"{settings.SITE_NAME} yönetim"
admin.site.site_title = settings.SITE_NAME

urlpatterns = [
    path("yonetim/", admin.site.urls),
    path("", include("accounts.urls")),
    path("", include("polls.urls")),
]

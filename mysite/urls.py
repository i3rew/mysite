"""mysite URL Configuration."""

from django.urls import path
from tracking import views


urlpatterns = [
    path("scan/<str:token>", views.scan_redirect, name="scan_and_redirect"),
    path("", views.qr_index, name="qr_index"),
]

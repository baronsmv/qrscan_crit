from django.urls import path

from .views import bienvenida, cuenta_regresiva, guardar_foto

urlpatterns = [
    path("", bienvenida, name="bienvenida"),
    path("cuenta-regresiva", cuenta_regresiva, name="cuenta_regresiva"),
    path("guardar-foto/", guardar_foto, name="guardar_foto"),
]

from django.urls import path
from . import views

urlpatterns = [
    path("", views.landing, name="landing"),
    path("play/", views.play_game, name="play"),
    path("move/", views.move, name="move"),
    path("letter/", views.set_letter, name="set_letter"),
    path("reset/", views.reset, name="reset"),
    path("customize/", views.customize_board, name="customize"),
]
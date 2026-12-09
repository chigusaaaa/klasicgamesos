from django.urls import path

from . import views

app_name = 'game'

urlpatterns = [
    path('', views.landing_page, name='landing_page'),
    path('game/', views.game_page, name='game_page'),
]

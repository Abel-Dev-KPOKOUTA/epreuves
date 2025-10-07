from django.urls import path
from . import views

app_name = 'subscriptions'

urlpatterns = [
    path('abonnements/', views.liste_abonnements, name='liste_abonnements'),
    path('souscrire/<int:abonnement_id>/', views.souscrire_abonnement, name='souscrire_abonnement'),
    path('paiement/', views.paiement, name='paiement'),
]
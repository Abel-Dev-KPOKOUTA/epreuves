from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    # Tableau de bord principal avec tableau des épreuves
    path('', views.user_dashboard, name='user_dashboard'),
    
    # Navigation par classe et période
    path('classe/<int:classe_id>/matieres/', views.liste_matieres, name='liste_matieres'),
    path('classe/<int:classe_id>/s<int:semestre>/t<int:trimestre>/', views.liste_par_periode, name='liste_par_periode'),
    
    # Gestion des épreuves personnelles
    path('mes-epreuves/', views.mes_epreuves, name='mes_epreuves'),
    path('mes-epreuves/favoris/', views.mes_epreuves_favoris, name='mes_epreuves_favoris'),
    path('mes-epreuves/telechargements/', views.mes_telechargements, name='mes_telechargements'),
    
    # Recherche avancée
    path('recherche/', views.recherche_epreuves, name='recherche_epreuves'),
    
    # Gestion des abonnements
    path('mon-abonnement/', views.mon_abonnement, name='mon_abonnement'),
    
    # Profil utilisateur
    path('mon-profil/', views.mon_profil, name='mon_profil'),
    path('mon-profil/modifier/', views.modifier_profil, name='modifier_profil'),
]
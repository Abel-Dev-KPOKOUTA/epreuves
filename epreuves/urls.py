from django.urls import path
from . import views

app_name = 'epreuves'

urlpatterns = [
    # Navigation principale
    path('classe/<int:classe_id>/', views.liste_matieres, name='liste_matieres'),
    path('matiere/<int:matiere_id>/', views.liste_epreuves, name='liste_epreuves'),
    path('livres/', views.liste_livres, name='liste_livres'),
    
    # Actions utilisateur
    path('telecharger/<int:epreuve_id>/<str:type_fichier>/', views.telecharger_epreuve, name='telecharger_epreuve'),
    path('favori/ajouter/<int:epreuve_id>/', views.ajouter_favori, name='ajouter_favori'),
    path('favori/retirer/<int:epreuve_id>/', views.retirer_favori, name='retirer_favori'),
]
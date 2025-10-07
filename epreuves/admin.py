from django.contrib import admin
from epreuves.models import Classe, Matiere, Epreuve , Livre

@admin.register(Classe)
class ClasseAdmin(admin.ModelAdmin):
    list_display = ['nom', 'ordre']
    ordering = ['ordre']

@admin.register(Matiere)
class MatiereAdmin(admin.ModelAdmin):
    list_display = ['nom', 'classe']
    list_filter = ['classe']

@admin.register(Epreuve)
class EpreuveAdmin(admin.ModelAdmin):
    list_display = ['titre', 'matiere', 'semestre','trimestre', 'corrige_disponible']
    list_filter = ['matiere__classe', 'matiere', 'semestre', 'trimestre']
    
    def corrige_disponible(self, obj):
        return obj.fichier_corrige is not None
    corrige_disponible.boolean = True
    corrige_disponible.short_description = 'Corrigé disponible'

@admin.register(Livre)
class LivreAdmin(admin.ModelAdmin):
    list_display = ['titre', 'classe']
    list_filter = ['classe']



from django.contrib import admin
from .models import Classe, Matiere, Epreuve, Livre, DownloadHistory, UserFavorite, UserSubscription

# ... tes classes admin existantes ...

@admin.register(DownloadHistory)
class DownloadHistoryAdmin(admin.ModelAdmin):
    list_display = ['user', 'epreuve', 'type_fichier', 'date_download']
    list_filter = ['type_fichier', 'date_download']
    search_fields = ['user__username', 'epreuve__titre']

@admin.register(UserFavorite)
class UserFavoriteAdmin(admin.ModelAdmin):
    list_display = ['user', 'epreuve', 'date_ajout']
    list_filter = ['date_ajout']
    search_fields = ['user__username', 'epreuve__titre']

@admin.register(UserSubscription)
class UserSubscriptionAdmin(admin.ModelAdmin):
    list_display = ['user', 'type_abonnement', 'date_debut', 'date_fin', 'statut']
    list_filter = ['type_abonnement', 'statut', 'date_debut']
    search_fields = ['user__username']
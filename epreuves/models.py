from django.db import models
from django.contrib.auth.models import User

class Classe(models.Model):
    nom = models.CharField(max_length=100)
    ordre = models.IntegerField()
    
    class Meta:
        ordering = ['ordre']
    
    def __str__(self):
        return self.nom

class Matiere(models.Model):
    nom = models.CharField(max_length=100)
    classe = models.ForeignKey(Classe, on_delete=models.CASCADE, related_name='matieres')
    
    def __str__(self):
        return f"{self.nom} - {self.classe.nom}"

class Epreuve(models.Model):
    SEMESTRES = [
        (1, 'Semestre 1'),
        (2, 'Semestre 2'),
    ]
    
    TRIMESTRES = [
        (1, 'Trimestre 1'),
        (2, 'Trimestre 2'), 
        (3, 'Trimestre 3'),
    ]
    
    titre = models.CharField(max_length=200)
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name='epreuves')
    semestre = models.IntegerField(choices=SEMESTRES)
    trimestre = models.IntegerField(choices=TRIMESTRES)
    fichier_epreuve = models.FileField(upload_to='epreuves/')
    fichier_corrige = models.FileField(upload_to='corriges/', blank=True, null=True)
    date_ajout = models.DateTimeField(auto_now_add=True)
    
    def corrige_disponible(self):
        return self.fichier_corrige is not None
    
    def __str__(self):
        return self.titre

class Livre(models.Model):
    titre = models.CharField(max_length=200)
    classe = models.ForeignKey(Classe, on_delete=models.CASCADE, related_name='livres')
    fichier = models.FileField(upload_to='livres/')
    date_ajout = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.titre

class DownloadHistory(models.Model):
    """Historique des téléchargements des utilisateurs"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='downloads')
    epreuve = models.ForeignKey(Epreuve, on_delete=models.CASCADE)  # ⚠️ CORRIGÉ : pas de guillemets
    date_download = models.DateTimeField(auto_now_add=True)
    type_fichier = models.CharField(max_length=20, choices=[('epreuve', 'Épreuve'), ('corrige', 'Corrigé')])
    
    class Meta:
        verbose_name = "Historique de téléchargement"
        verbose_name_plural = "Historiques de téléchargement"
        ordering = ['-date_download']
    
    def __str__(self):
        return f"{self.user.username} - {self.epreuve.titre} ({self.type_fichier})"

class UserFavorite(models.Model):
    """Épreuves favorites des utilisateurs"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    epreuve = models.ForeignKey(Epreuve, on_delete=models.CASCADE)  # ⚠️ CORRIGÉ : pas de guillemets
    date_ajout = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Favori utilisateur"
        verbose_name_plural = "Favoris utilisateurs"
        unique_together = ['user', 'epreuve']  # Évite les doublons
        ordering = ['-date_ajout']
    
    def __str__(self):
        return f"{self.user.username} - {self.epreuve.titre}"

class UserSubscription(models.Model):
    """Abonnements des utilisateurs"""
    ABONNEMENT_CHOICES = [
        ('gratuit', 'Gratuit'),
        ('mensuel', 'Mensuel'),
        ('trimestriel', 'Trimestriel'),
        ('annuel', 'Annuel')
    ]
    
    STATUT_CHOICES = [
        ('actif', 'Actif'),
        ('inactif', 'Inactif'),
        ('expire', 'Expiré')
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='subscription')
    type_abonnement = models.CharField(max_length=50, choices=ABONNEMENT_CHOICES, default='gratuit')
    date_debut = models.DateTimeField(auto_now_add=True)  # ⚠️ CORRIGÉ : auto_now_add
    date_fin = models.DateTimeField()
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='actif')
    
    class Meta:
        verbose_name = "Abonnement utilisateur"
        verbose_name_plural = "Abonnements utilisateurs"
    
    def __str__(self):
        return f"{self.user.username} - {self.type_abonnement} ({self.statut})"
    
    def est_actif(self):
        """Vérifie si l'abonnement est actif et n'a pas expiré"""
        from django.utils import timezone
        return self.statut == 'actif' and self.date_fin > timezone.now()
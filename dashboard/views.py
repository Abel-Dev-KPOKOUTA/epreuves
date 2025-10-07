from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from epreuves.models import Classe, Epreuve, Livre, Matiere, DownloadHistory, UserFavorite
from django.utils import timezone
from datetime import timedelta
from django.db.models import Count, Q

@login_required
def user_dashboard(request):
    """Dashboard principal avec tableau des épreuves par classe/semestre/trimestre"""
    
    # Dates pour les calculs
    date_limite = timezone.now() - timedelta(days=30)
    
    # Statistiques globales
    total_epreuves = Epreuve.objects.count()
    corriges_count = Epreuve.objects.filter(fichier_corrige__isnull=False).count()
    
    # Classes avec toutes les statistiques nécessaires
    classes = Classe.objects.prefetch_related('matieres', 'matieres__epreuves').order_by('ordre')
    
    # Ajouter les counts pour chaque semestre/trimestre
    for classe in classes:
        # Semestre 1
        classe.s1_t1 = Epreuve.objects.filter(
            matiere__classe=classe, semestre=1, trimestre=1
        ).count()
        classe.s1_t2 = Epreuve.objects.filter(
            matiere__classe=classe, semestre=1, trimestre=2
        ).count()
        classe.s1_t3 = Epreuve.objects.filter(
            matiere__classe=classe, semestre=1, trimestre=3
        ).count()
        
        # Semestre 2
        classe.s2_t1 = Epreuve.objects.filter(
            matiere__classe=classe, semestre=2, trimestre=1
        ).count()
        classe.s2_t2 = Epreuve.objects.filter(
            matiere__classe=classe, semestre=2, trimestre=2
        ).count()
        classe.s2_t3 = Epreuve.objects.filter(
            matiere__classe=classe, semestre=2, trimestre=3
        ).count()
        
        # Déterminer le niveau (college ou lycee)
        classe_nom = classe.nom.lower()
        if any(niveau in classe_nom for niveau in ['6ème', '6eme', '5ème', '5eme', '4ème', '4eme', '3ème', '3eme', 'sixieme', 'cinquieme', 'quatrieme', 'troisieme']):
            classe.niveau = 'college'
        else:
            classe.niveau = 'lycee'
    
    # Épreuves récentes (pour d'autres sections si nécessaire)
    epreuves_recentes = Epreuve.objects.select_related(
        'matiere', 'matiere__classe'
    ).filter(
        date_ajout__gte=date_limite
    ).order_by('-date_ajout')[:8]
    
    # Téléchargements de l'utilisateur
    telechargements_count = DownloadHistory.objects.filter(user=request.user).count()
    
    # Calcul du pourcentage de corrigés disponibles
    pourcentage_corriges = (corriges_count / total_epreuves * 100) if total_epreuves > 0 else 0
    
    context = {
        # Statistiques principales
        'total_epreuves': total_epreuves,
        'corriges_count': corriges_count,
        'pourcentage_corriges': round(pourcentage_corriges, 1),
        'telechargements_count': telechargements_count,
        'abonnement_type': getattr(request.user, 'abonnement_type', 'Gratuit'),
        
        # Contenu principal
        'classes': classes,
        'epreuves_recentes': epreuves_recentes,
        
        # Calculs supplémentaires
        'total_matieres': Matiere.objects.count(),
        'total_classes': classes.count(),
        'epreuves_semestre1': Epreuve.objects.filter(semestre=1).count(),
        'epreuves_semestre2': Epreuve.objects.filter(semestre=2).count(),
    }
    
    return render(request, 'dashboard/dashboard.html', context)


@login_required
def liste_par_periode(request, classe_id, semestre, trimestre):
    """Liste des épreuves filtrées par classe, semestre et trimestre"""
    
    classe = get_object_or_404(Classe, id=classe_id)
    
    # Récupérer toutes les épreuves pour cette période
    epreuves = Epreuve.objects.filter(
        matiere__classe=classe,
        semestre=semestre,
        trimestre=trimestre
    ).select_related('matiere', 'matiere__classe').order_by('matiere__nom', '-date_ajout')
    
    # Organiser par matière
    matieres_dict = {}
    for epreuve in epreuves:
        matiere_nom = epreuve.matiere.nom
        if matiere_nom not in matieres_dict:
            matieres_dict[matiere_nom] = []
        matieres_dict[matiere_nom].append(epreuve)
    
    context = {
        'classe': classe,
        'semestre': semestre,
        'trimestre': trimestre,
        'epreuves': epreuves,
        'matieres_dict': matieres_dict,
        'total_epreuves': epreuves.count(),
    }
    
    return render(request, 'dashboard/liste_par_periode.html', context)






@login_required
def liste_matieres(request, classe_id):
    """Liste des matières d'une classe avec statistiques"""
    
    classe = get_object_or_404(Classe, id=classe_id)
    
    # Récupérer toutes les matières avec leurs épreuves
    matieres = Matiere.objects.filter(classe=classe).prefetch_related('epreuves')
    
    # Ajouter les statistiques pour chaque matière
    for matiere in matieres:
        matiere.total_epreuves = matiere.epreuves.count()
        matiere.corriges_disponibles = matiere.epreuves.filter(
            fichier_corrige__isnull=False
        ).count()
        
        # Stats par semestre ET trimestre
        matiere.s1_t1 = matiere.epreuves.filter(semestre=1, trimestre=1).count()
        matiere.s1_t2 = matiere.epreuves.filter(semestre=1, trimestre=2).count()
        matiere.s1_t3 = matiere.epreuves.filter(semestre=1, trimestre=3).count()
        matiere.s2_t1 = matiere.epreuves.filter(semestre=2, trimestre=1).count()
        matiere.s2_t2 = matiere.epreuves.filter(semestre=2, trimestre=2).count()
        matiere.s2_t3 = matiere.epreuves.filter(semestre=2, trimestre=3).count()
    
    context = {
        'classe': classe,
        'matieres': matieres,
        'total_matieres': matieres.count(),
        'total_epreuves': sum(m.total_epreuves for m in matieres),
    }
    
    return render(request, 'dashboard/liste_matieres.html', context)






@login_required
def mes_epreuves(request):
    """Épreuves récemment consultées par l'utilisateur"""
    
    epreuves_consultees = Epreuve.objects.select_related(
        'matiere', 'matiere__classe'
    ).order_by('-date_ajout')[:20]
    
    context = {
        'epreuves_consultees': epreuves_consultees,
        'total_telechargements': DownloadHistory.objects.filter(user=request.user).count(),
    }
    
    return render(request, 'dashboard/mes_epreuves.html', context)


@login_required
def mes_epreuves_favoris(request):
    """Affiche les épreuves marquées comme favorites"""
    
    epreuves_favorites = UserFavorite.objects.filter(
        user=request.user
    ).select_related(
        'epreuve', 
        'epreuve__matiere', 
        'epreuve__matiere__classe'
    ).order_by('-date_ajout')
    
    context = {
        'epreuves_favorites': epreuves_favorites,
        'total_favoris': epreuves_favorites.count(),
    }
    
    return render(request, 'dashboard/mes_epreuves_favoris.html', context)


@login_required
def mes_telechargements(request):
    """Historique des téléchargements de l'utilisateur"""
    
    telechargements = DownloadHistory.objects.filter(
        user=request.user
    ).select_related(
        'epreuve', 
        'epreuve__matiere', 
        'epreuve__matiere__classe'
    ).order_by('-date_download')
    
    # Statistiques
    total_telechargements = telechargements.count()
    dernier_telechargement = telechargements.first()
    
    # Grouper par matière
    from collections import defaultdict
    par_matiere = defaultdict(int)
    for dl in telechargements:
        par_matiere[dl.epreuve.matiere.nom] += 1
    
    context = {
        'telechargements': telechargements,
        'total_telechargements': total_telechargements,
        'dernier_telechargement': dernier_telechargement,
        'par_matiere': dict(par_matiere),
    }
    
    return render(request, 'dashboard/mes_telechargements.html', context)


@login_required
def mon_abonnement(request):
    """Informations sur l'abonnement de l'utilisateur"""
    
    # À adapter selon ton modèle d'abonnement
    abonnement_info = {
        'type': getattr(request.user, 'abonnement_type', 'Gratuit'),
        'date_debut': getattr(request.user, 'abonnement_debut', None),
        'date_fin': getattr(request.user, 'abonnement_fin', None),
        'statut': 'Actif' if hasattr(request.user, 'is_subscribed') and request.user.is_subscribed else 'Inactif',
        'prochain_paiement': None,
    }
    
    # Historique des paiements (à adapter selon ton modèle)
    historique_paiements = []
    
    context = {
        'abonnement': abonnement_info,
        'historique_paiements': historique_paiements,
    }
    
    return render(request, 'dashboard/mon_abonnement.html', context)


@login_required
def mon_profil(request):
    """Page de profil utilisateur"""
    
    # Statistiques utilisateur
    stats = {
        'total_telechargements': DownloadHistory.objects.filter(user=request.user).count(),
        'total_favoris': UserFavorite.objects.filter(user=request.user).count(),
        'membre_depuis': (timezone.now() - request.user.date_joined).days,
    }
    
    context = {
        'user': request.user,
        'date_inscription': request.user.date_joined,
        'derniere_connexion': request.user.last_login,
        'stats': stats,
    }
    
    return render(request, 'dashboard/mon_profil.html', context)


@login_required
def modifier_profil(request):
    """Modification du profil utilisateur"""
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        
        # Validation et mise à jour
        if username and username != request.user.username:
            # Vérifier si le username existe déjà
            from django.contrib.auth.models import User
            if User.objects.filter(username=username).exclude(id=request.user.id).exists():
                messages.error(request, 'Ce nom d\'utilisateur est déjà pris.')
                return render(request, 'dashboard/modifier_profil.html')
            request.user.username = username
        
        if email:
            request.user.email = email
        
        if first_name:
            request.user.first_name = first_name
            
        if last_name:
            request.user.last_name = last_name
        
        request.user.save()
        messages.success(request, '✅ Profil mis à jour avec succès!')
        return redirect('dashboard:mon_profil')
    
    return render(request, 'dashboard/modifier_profil.html', {
        'user': request.user
    })


@login_required
def recherche_epreuves(request):
    """Recherche d'épreuves avancée"""
    
    query = request.GET.get('q', '')
    classe_id = request.GET.get('classe')
    matiere_id = request.GET.get('matiere')
    semestre = request.GET.get('semestre')
    trimestre = request.GET.get('trimestre')
    
    # Base queryset
    epreuves = Epreuve.objects.select_related(
        'matiere', 'matiere__classe'
    ).all()
    
    # Filtres
    if query:
        epreuves = epreuves.filter(
            Q(titre__icontains=query) |
            Q(matiere__nom__icontains=query) |
            Q(matiere__classe__nom__icontains=query)
        )
    
    if classe_id:
        epreuves = epreuves.filter(matiere__classe_id=classe_id)
    
    if matiere_id:
        epreuves = epreuves.filter(matiere_id=matiere_id)
    
    if semestre:
        epreuves = epreuves.filter(semestre=semestre)
    
    if trimestre:
        epreuves = epreuves.filter(trimestre=trimestre)
    
    epreuves = epreuves.order_by('-date_ajout')
    
    context = {
        'epreuves': epreuves,
        'query': query,
        'total_resultats': epreuves.count(),
        'classes': Classe.objects.all(),
        'matieres': Matiere.objects.all(),
    }
    
    return render(request, 'dashboard/recherche_epreuves.html', context)
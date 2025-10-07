from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.contrib import messages
from .models import Classe, Matiere, Epreuve, Livre, DownloadHistory, UserFavorite

def accueil(request):
    classes = Classe.objects.all().order_by('ordre')
    return render(request, 'epreuves/accueil.html', {'classes': classes})

def liste_matieres(request, classe_id):
    classe = get_object_or_404(Classe, id=classe_id)
    matieres = classe.matieres.all()
    
    if not request.user.is_authenticated:
        # Mode aperçu pour les non-connectés
        return render(request, 'epreuves/apercu_matieres.html', {
            'classe': classe,
            'matieres': matieres,
            'mode_apercu': True
        })
    
    # Mode complet pour les connectés
    return render(request, 'epreuves/matieres.html', {
        'classe': classe,
        'matieres': matieres
    })

def liste_epreuves(request, matiere_id):
    matiere = get_object_or_404(Matiere, id=matiere_id)
    epreuves = matiere.epreuves.all().order_by('semestre', 'trimestre', '-date_ajout')
    
    # Vérifier si l'utilisateur a des favoris pour cette matière
    epreuves_favorites = []
    if request.user.is_authenticated:
        epreuves_favorites = UserFavorite.objects.filter(
            user=request.user, 
            epreuve__in=epreuves
        ).values_list('epreuve_id', flat=True)
    
    return render(request, 'epreuves/epreuves.html', {
        'matiere': matiere,
        'epreuves': epreuves,
        'epreuves_favorites': list(epreuves_favorites)
    })

'''
@login_required
def telecharger_epreuve(request, epreuve_id, type_fichier):
    """Gère le téléchargement et l'historique"""
    epreuve = get_object_or_404(Epreuve, id=epreuve_id)
    
    # Vérifier que le fichier existe
    if type_fichier == 'epreuve':
        fichier = epreuve.fichier_epreuve
    elif type_fichier == 'corrige' and epreuve.corrige_disponible():
        fichier = epreuve.fichier_corrige
    else:
        messages.error(request, "Fichier non disponible.")
        return HttpResponseRedirect(reverse('epreuves:liste_epreuves', args=[epreuve.matiere.id]))
    
    # Enregistrer dans l'historique des téléchargements
    DownloadHistory.objects.create(
        user=request.user,
        epreuve=epreuve,
        type_fichier=type_fichier
    )
    
    # Créer la réponse de téléchargement
    response = HttpResponseRedirect(fichier.url)
    response['Content-Disposition'] = f'attachment; filename="{fichier.name}"'
    
    messages.success(request, f"Téléchargement de {type_fichier} réussi !")
    return response

    '''

from django.http import FileResponse, Http404
import os
from django.utils.text import slugify

@login_required
def telecharger_epreuve(request, epreuve_id, type_fichier):
    """Gère le téléchargement et l'historique"""
    epreuve = get_object_or_404(Epreuve, id=epreuve_id)
    
    # Vérifier que le fichier existe
    if type_fichier == 'epreuve':
        fichier = epreuve.fichier_epreuve
    elif type_fichier == 'corrige' and epreuve.fichier_corrige:
        fichier = epreuve.fichier_corrige
    else:
        messages.error(request, "Fichier non disponible.")
        return HttpResponseRedirect(reverse('epreuves:liste_epreuves', args=[epreuve.matiere.id]))
    
    if not fichier:
        raise Http404("Fichier non disponible")
    
    # Enregistrer dans l'historique des téléchargements
    DownloadHistory.objects.create(
        user=request.user,
        epreuve=epreuve,
        type_fichier=type_fichier
    )
    
    # Créer un nom de fichier propre pour le téléchargement
    if type_fichier == 'epreuve':
        nom_fichier = f"{slugify(epreuve.titre)}_epreuve{os.path.splitext(fichier.name)[1]}"
    else:
        nom_fichier = f"{slugify(epreuve.titre)}_corrige{os.path.splitext(fichier.name)[1]}"
    
    # Retourner le fichier en téléchargement
    response = FileResponse(fichier.open(), as_attachment=True, filename=nom_fichier)
    
    messages.success(request, f"Téléchargement du {type_fichier} réussi !")
    return response


@login_required
def ajouter_favori(request, epreuve_id):
    """Ajouter une épreuve aux favoris"""
    epreuve = get_object_or_404(Epreuve, id=epreuve_id)
    
    favori, created = UserFavorite.objects.get_or_create(
        user=request.user,
        epreuve=epreuve
    )
    
    if created:
        messages.success(request, f"'{epreuve.titre}' ajouté aux favoris !")
    else:
        messages.info(request, f"'{epreuve.titre}' est déjà dans vos favoris.")
    
    return HttpResponseRedirect(reverse('epreuves:liste_epreuves', args=[epreuve.matiere.id]))

@login_required
def retirer_favori(request, epreuve_id):
    """Retirer une épreuve des favoris"""
    epreuve = get_object_or_404(Epreuve, id=epreuve_id)
    
    deleted_count = UserFavorite.objects.filter(
        user=request.user,
        epreuve=epreuve
    ).delete()[0]
    
    if deleted_count > 0:
        messages.success(request, f"'{epreuve.titre}' retiré des favoris.")
    else:
        messages.info(request, f"'{epreuve.titre}' n'était pas dans vos favoris.")
    
    return HttpResponseRedirect(reverse('epreuves:liste_epreuves', args=[epreuve.matiere.id]))

def liste_livres(request):
    livres = Livre.objects.all().order_by('-date_ajout')
    
    # Filtrer par classe si un paramètre est fourni
    classe_id = request.GET.get('classe')
    if classe_id:
        livres = livres.filter(classe_id=classe_id)
    
    classes = Classe.objects.all().order_by('ordre')
    
    return render(request, 'epreuves/livres.html', {
        'livres': livres,
        'classes': classes,
        'classe_selectionnee': classe_id
    })
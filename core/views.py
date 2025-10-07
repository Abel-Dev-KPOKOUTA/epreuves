from django.shortcuts import render,redirect
from epreuves.models import Classe,Epreuve, Matiere
from django.contrib.auth.models import User
from django.core.cache import cache
from django.views.decorators.cache import cache_page
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings

# Dans core/views.py

@cache_page(60 * 15)  # Cache 15 minutes
def accueil(request):
    classes = Classe.objects.all().order_by('ordre')

    # Statistiques dynamiques

    stats = {
        'total_epreuves': Epreuve.objects.count(),
        'total_matieres': Matiere.objects.count(),
        'total_utilisateurs': User.objects.count(),
    }
    
    return render(request, 'core/accueil.html', {
        'classes': classes,
        'stats': stats
    })


def a_propos(request):
    return render(request, 'core/a_propos.html')




def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        # Envoyer l'email (à configurer avec vos paramètres SMTP)
        try:
            send_mail(
                f"Contact EpreuvesPro: {subject}",
                f"Nom: {name}\nEmail: {email}\n\nMessage:\n{message}",
                settings.DEFAULT_FROM_EMAIL,
                ['contact@epreuvespro.bj'],  # Remplacez par votre email
                fail_silently=False,
            )
            messages.success(request, '✅ Votre message a été envoyé avec succès ! Nous vous répondrons dans les plus brefs délais.')
            return redirect('core:contact')
        except Exception as e:
            messages.error(request, '❌ Une erreur est survenue lors de l\'envoi de votre message. Veuillez réessayer.')
    
    return render(request, 'core/contact.html')
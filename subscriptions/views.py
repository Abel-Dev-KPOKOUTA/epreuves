from django.shortcuts import render
from django.contrib.auth.decorators import login_required

@login_required
def liste_abonnements(request):
    abonnements = [
        {'id': 1, 'nom': 'Mensuel', 'prix': 2000, 'duree': '1 mois'},
        {'id': 2, 'nom': 'Trimestriel', 'prix': 5000, 'duree': '3 mois'},
        {'id': 3, 'nom': 'Annuel', 'prix': 15000, 'duree': '12 mois'},
    ]
    return render(request, 'subscriptions/abonnements.html', {'abonnements': abonnements})

@login_required
def souscrire_abonnement(request, abonnement_id):
    # Logique de souscription
    return render(request, 'subscriptions/souscription.html')

@login_required
def paiement(request):
    # Logique de paiement
    return render(request, 'subscriptions/paiement.html')
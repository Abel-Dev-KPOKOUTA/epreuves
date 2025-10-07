from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User

def inscription(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Inscription réussie ! Bienvenue sur EpreuvesPro.')
            
            # Redirection intelligente
            if user.is_superuser:
                return redirect('/admin/')
            return redirect('dashboard:user_dashboard')
    else:
        form = UserCreationForm()
    
    return render(request, 'accounts/inscription.html', {'form': form})

def connexion(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f'Bienvenue {username} !')
                
                # Redirection intelligente
                if user.is_superuser:
                    return redirect('/admin/')
                return redirect('dashboard:user_dashboard')
    else:
        form = AuthenticationForm()
    
    return render(request, 'accounts/connexion.html', {'form': form})

def deconnexion(request):
    logout(request)
    messages.info(request, 'Vous avez été déconnecté avec succès.')
    return redirect('core:accueil')

@login_required
def profil(request):
    return render(request, 'accounts/profil.html')
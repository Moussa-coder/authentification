from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.views import (
    PasswordResetView,
    PasswordResetDoneView,
    PasswordResetConfirmView,
    PasswordResetCompleteView,
)
from django.urls import reverse_lazy
from .forms import RegisterForm, CustomLoginForm, CustomPasswordResetForm, CustomSetPasswordForm


# ─────────────────────────────────────────
# 📝 Inscription
# ────────────────────────────────────────
def register_view(request):
    # Redirige si déjà connecté
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # ✅ Connexion automatique après inscription
            login(request, user)
            messages.success(request, f"Bienvenue {user.username} ! Votre compte a été créé avec succès.")
            return redirect('dashboard')
        else:
            messages.error(request, "Veuillez corriger les erreurs ci-dessous.")
    else:
        form = RegisterForm()

    return render(request, 'register.html', {'form': form})


# ─────────────────────────────────────────
# 🔑 Connexion
# ─────────────────────────────────────────
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)

            if user is not None:
                login(request, user)
                messages.success(request, f"Bon retour, {user.username} !")

                # ✅ Redirection vers la page demandée initialement (si elle existe)
                next_url = request.GET.get('next')
                return redirect(next_url if next_url else 'dashboard')
            else:
                messages.error(request, "Nom d'utilisateur ou mot de passe incorrect.")
        else:
            messages.error(request, "Nom d'utilisateur ou mot de passe incorrect.")
    else:
        form = CustomLoginForm()

    return render(request, 'login.html', {'form': form})


# ─────────────────────────────────────────
# 🚪 Déconnexion
# ─────────────────────────────────────────
@login_required
def logout_view(request):
    # ✅ Logout uniquement via POST (sécurité CSRF)
    if request.method == 'POST':
        logout(request)
        messages.info(request, "Vous avez été déconnecté avec succès.")
        return redirect('login')
    return redirect('dashboard')


# ─────────────────────────────────────────
# 📊 Dashboard
# ─────────────────────────────────────────
@login_required
def dashboard_view(request):
    context = {
        'user': request.user,
        'profile': request.user.profile,
    }
    return render(request, 'dashboard.html', context)


# ─────────────────────────────────────────
# 🔁 Reset mot de passe (vues basées classes)
# ─────────────────────────────────────────
class CustomPasswordResetView(PasswordResetView):
    form_class = CustomPasswordResetForm
    template_name = 'reset_password.html'
    email_template_name = 'password_reset_email.html'
    subject_template_name = 'password_reset_subject.txt'
    success_url = reverse_lazy('password_reset_done')


class CustomPasswordResetDoneView(PasswordResetDoneView):
    template_name = 'password_reset_done.html'


class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    form_class = CustomSetPasswordForm
    template_name = 'password_reset_confirm.html'
    success_url = reverse_lazy('password_reset_complete')


class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = 'password_reset_complete.html'
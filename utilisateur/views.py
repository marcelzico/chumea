from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.views.decorators.http import require_http_methods

from utilisateur.forms import LoginForm


@require_http_methods(['GET', 'POST'])
def login_view(request):
    if request.user.is_authenticated:
        return redirect('utilisateur:accueil')
    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        next_url = request.GET.get('next') or 'utilisateur:accueil'
        return redirect(next_url)
    return render(request, 'utilisateur/login.html', {'form': form})


@require_http_methods(['GET', 'POST'])
def logout_view(request):
    logout(request)
    return redirect('utilisateur:login')


@login_required
def accueil_view(request):
    return render(request, 'utilisateur/accueil.html', {'user': request.user})


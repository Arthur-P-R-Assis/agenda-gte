from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from agenda.models import LogSistema
from agenda.utils import registrar_log

def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        
        # O authenticate do Django percorre os backends definidos no settings.py
        # (LDAPBackend e ModelBackend) automaticamente.
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            if user.is_active:
                login(request, user)
                registrar_log(user, LogSistema.ACTION_AUTH, "Sessão", "Efetuou login no sistema")
                next_url = request.GET.get("next", "dashboard")
                if not url_has_allowed_host_and_scheme(
                    next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
                ) and next_url != "dashboard":
                    next_url = "dashboard"
                return redirect(next_url)
            else:
                messages.error(request, "Esta conta está desativada.")
        else:
            messages.error(request, "Usuário ou senha incorretos.")
    
    # Mantém o formulário limpo ou renderiza a página de login
    return render(request, "agenda/auth/login.html")


def logout_view(request):
    if request.user.is_authenticated:
        registrar_log(request.user, LogSistema.ACTION_AUTH, "Sessão", "Efetuou logout do sistema")
        logout(request)
    return redirect("login")
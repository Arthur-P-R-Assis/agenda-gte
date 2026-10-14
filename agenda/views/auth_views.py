from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.shortcuts import redirect, render

from agenda.models import LogSistema
from agenda.utils import registrar_log

def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        username = request.POST.get("username")
        password = request.POST.get("password")
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None and user.is_active:
            login(request, user)
            registrar_log(user, LogSistema.ACTION_AUTH, "Sessão", "Efetuou login no sistema")
            next_url = request.GET.get("next", "dashboard")
            return redirect(next_url)
        else:
            messages.error(request, "Utilizador ou senha inválidos.")
    else:
        form = AuthenticationForm()

    return render(request, "agenda/auth/login.html", {"form": form})


def logout_view(request):
    if request.user.is_authenticated:
        registrar_log(request.user, LogSistema.ACTION_AUTH, "Sessão", "Efetuou logout do sistema")
        logout(request)
    return redirect("login")
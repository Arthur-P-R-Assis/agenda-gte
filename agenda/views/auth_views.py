from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.shortcuts import redirect, render
from django.contrib.auth.models import User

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

def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')

        if password != password_confirm:
            messages.error(request, 'As senhas não coincidem.')
            return render(request, 'agenda/auth/register.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Este nome de usuário já está em uso.')
            return render(request, 'agenda/auth/register.html')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )
        user.save()

        messages.success(request, 'Conta criada com sucesso! Você já pode fazer login.')
        return redirect('login')

    return render(request, 'agenda/auth/register.html')
from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver
from django.db.models import Q
from .models import Funcionario

@receiver(user_logged_in)
def vincular_funcionario_ao_login(sender, request, user, **kwargs):
    """
    Sempre que um usuário faz login, verifica se ele já tem um funcionário vinculado.
    Se não tiver, tenta associar automaticamente pelo nome completo ou e-mail.
    """
    # Verifica se o usuário já possui um perfil de funcionário associado
    if hasattr(user, 'funcionario') and user.funcionario:
        return

    # Tenta encontrar um funcionário pelo e-mail ou pelo nome completo (First Name + Last Name)
    nome_completo = f"{user.first_name} {user.last_name}".strip()
    
    funcionario = None
    if user.email:
        # Se houver campo de e-mail no funcionário, pode procurar por ele também
        pass

    if nome_completo:
        # Procura um funcionário cujo nome coincida com o nome vindo do AD
        funcionario = Funcionario.objects.filter(
            Q(nome__iexact=nome_completo) & Q(user__isnull=True)
        ).first()

    # Se encontrou o funcionário correspondente livre, faz a ponte automática!
    if funcionario:
        funcionario.user = user
        funcionario.save()
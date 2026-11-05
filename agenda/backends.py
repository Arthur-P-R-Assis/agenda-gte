"""
Backends de autenticação que carregam o usuário já com o Funcionario associado.

O base.html acessa request.user.funcionario em toda página (sidebar). Sem
select_related isso vira uma consulta extra por requisição. Aqui o Django
busca usuário + funcionario em uma única query ao restaurar a sessão.

O backend usado para restaurar o usuário é o mesmo que o autenticou, por isso
existe uma versão para o ModelBackend e outra para o LDAPBackend.
"""
from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend


class _ComFuncionarioMixin:
    def get_user(self, user_id):
        User = get_user_model()
        try:
            user = User._default_manager.select_related("funcionario").get(pk=user_id)
        except (User.DoesNotExist, ValueError, TypeError):
            return None
        return user if getattr(user, "is_active", True) else None


class BackendComFuncionario(_ComFuncionarioMixin, ModelBackend):
    pass


try:
    from django_python3_ldap.auth import LDAPBackend

    class LDAPBackendComFuncionario(_ComFuncionarioMixin, LDAPBackend):
        pass

except ImportError:  # pacote LDAP ausente: só o ModelBackend fica disponível
    pass

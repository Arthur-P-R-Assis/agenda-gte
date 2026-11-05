from .models import LogSistema


def registrar_log(usuario, acao, modelo, descricao):
    """Função utilitária para registrar ações no histórico de auditoria."""
    if usuario and usuario.is_authenticated:
        LogSistema.objects.create(
            usuario=usuario,
            acao=acao,
            modelo=modelo,
            descricao=descricao
        )


def e_administrador(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)

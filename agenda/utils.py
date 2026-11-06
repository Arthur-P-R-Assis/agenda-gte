from typing import Optional
from django.db import transaction
from django.contrib.auth.models import AbstractBaseUser, AnonymousUser

from .models import LogSistema

# Limite máximo de registos mantidos na tabela de auditoria
LIMITE_LOGS_SISTEMA = 100


def registrar_log(
    usuario: Optional[AbstractBaseUser],
    acao: str,
    modelo: str,
    descricao: str,
    limite: int = LIMITE_LOGS_SISTEMA
) -> Optional[LogSistema]:
    """
    Regista uma ação no histórico de auditoria do sistema e remove automaticamente 
    os registos mais antigos para manter o tamanho da tabela controlado.
    """
    if not usuario or not usuario.is_authenticated:
        return None

    with transaction.atomic():
        log = LogSistema.objects.create(
            usuario=usuario,
            acao=acao,
            modelo=modelo,
            descricao=descricao
        )

        # Seleciona os IDs dos N registos mais recentes
        ids_recentes = list(
            LogSistema.objects.order_by('-id').values_list('id', flat=True)[:limite]
        )

        # Se atingiu o limite máximo, remove qualquer registo com ID inferior ao último permitido
        if len(ids_recentes) == limite:
            menor_id_permitido = ids_recentes[-1]
            LogSistema.objects.filter(id__lt=menor_id_permitido).delete()

    return log


def e_administrador(user: Optional[AbstractBaseUser]) -> bool:
    """Verifica se o utilizador está autenticado e possui privilégios de administrador."""
    return bool(user and user.is_authenticated and (user.is_staff or user.is_superuser))
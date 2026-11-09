from datetime import date, timedelta
from typing import Optional
from urllib.parse import urlencode

from django.contrib.auth.models import AbstractBaseUser
from django.db import transaction
from django.urls import reverse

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
    Logs de autenticação (login/logout) são ignorados.
    """
    if not usuario or not usuario.is_authenticated:
        return None

    # Bloqueia o registo de qualquer evento de login/logout/autenticação
    acoes_ignoradas = {"AUTH", "AUTENTICACAO", "LOGIN", "LOGOUT"}
    if acao in acoes_ignoradas:
        return None

    texto_analise = f"{modelo} {descricao}".lower()
    if any(termo in texto_analise for termo in ["login", "logout", "autenticação", "autenticacao"]):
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


def url_agenda_dia(data=None) -> str:
    """
    URL da Agenda do Dia para uma data (objeto date ou string ISO 'AAAA-MM-DD').
    Sem data, devolve a agenda de hoje.
    """
    base = reverse("agenda_dia")
    if not data:
        return base
    return f"{base}?{urlencode({'data': data})}"


def parse_mes(valor: Optional[str], hoje: date) -> date:
    """Converte 'AAAA-MM' no primeiro dia do mês; em caso de erro, usa o mês de hoje."""
    if valor:
        try:
            ano, mes = map(int, valor.split("-"))
            return date(ano, mes, 1)
        except (ValueError, TypeError):
            pass
    return hoje.replace(day=1)


def limites_mes(data_mes: date) -> tuple[date, date]:
    """Retorna (primeiro_dia, ultimo_dia) do mês de `data_mes`."""
    if data_mes.month == 12:
        proximo = date(data_mes.year + 1, 1, 1)
    else:
        proximo = date(data_mes.year, data_mes.month + 1, 1)
    return data_mes, proximo - timedelta(days=1)
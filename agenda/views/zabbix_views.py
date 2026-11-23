# agenda/views/zabbix_views.py
import logging

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

from agenda.services.zabbix_service import (
    ZabbixAPIError,
    obter_dados_mapa,
    testar_ping_host,
)
from agenda.utils import e_administrador

logger = logging.getLogger(__name__)


@login_required(login_url="login")
def mapa_rede(request):
    """Renderiza a página com a topologia de rede do Zabbix."""
    contexto = {
        "pagina_atual": "mapa_rede",
        "e_admin": e_administrador(request.user),
    }
    return render(request, "agenda/mapa_rede.html", contexto)


@login_required(login_url="login")
@require_GET
@never_cache
def mapa_rede_dados(request):
    """Endpoint JSON consumido pelo frontend para atualizar o mapa em tempo real.

    Quando o Zabbix está lento/indisponível mas há uma cópia recente em cache,
    o mapa é devolvido com "desatualizado": true (dentro de "mapa").
    """
    forcar = request.GET.get("refresh") == "1"
    try:
        dados = obter_dados_mapa(forcar_atualizacao=forcar)
        return JsonResponse({"ok": True, "mapa": dados})
    except ZabbixAPIError as exc:
        logger.warning("Erro ao consultar API do Zabbix: %s", exc)
        return JsonResponse({"ok": False, "erro": str(exc)}, status=502)
    except Exception:
        logger.exception("Erro inesperado ao carregar mapa do Zabbix")
        return JsonResponse(
            {"ok": False, "erro": "Erro interno ao processar os dados do mapa."},
            status=500,
        )


@login_required(login_url="login")
@require_GET
@never_cache
def mapa_rede_ping(request):
    """Executa teste de ping no equipamento selecionado via Zabbix."""
    hostid = request.GET.get("hostid", "").strip()
    try:
        resultado = testar_ping_host(hostid)
        return JsonResponse({"ok": True, "resultado": resultado})
    except ZabbixAPIError as exc:
        return JsonResponse({"ok": False, "erro": str(exc)}, status=502)
    except Exception:
        logger.exception("Erro inesperado ao testar ping no Zabbix")
        return JsonResponse(
            {"ok": False, "erro": "Erro interno ao executar teste de ping."},
            status=500,
        )


@login_required(login_url="login")
def diagnostico_zabbix(request):
    """TEMPORÁRIA: remover depois do teste."""
    if not e_administrador(request.user):
        return JsonResponse({"erro": "negado"}, status=403)

    import socket
    import time
    from urllib.parse import urlparse

    import requests
    from django.conf import settings

    u = urlparse(settings.ZABBIX_URL)
    host = u.hostname
    porta = u.port or (443 if u.scheme == "https" else 80)
    out = {"alvo": f"{host}:{porta}"}

    try:
        out["ip_resolvido"] = socket.gethostbyname(host)
    except Exception as exc:
        out["dns"] = f"falhou: {exc}"

    t0 = time.time()
    try:
        socket.create_connection((host, porta), timeout=8).close()
        out["tcp"] = "ok"
    except Exception as exc:
        out["tcp"] = f"falhou: {exc}"
    out["tcp_segundos"] = round(time.time() - t0, 2)

    try:
        out["ip_de_saida_do_servidor"] = requests.get("https://api.ipify.org", timeout=5).text
    except Exception as exc:
        out["ip_de_saida_do_servidor"] = f"erro: {exc}"

    return JsonResponse(out, json_dumps_params={"indent": 2})
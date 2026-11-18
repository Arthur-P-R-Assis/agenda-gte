# agenda/services/zabbix_service.py
import logging
from concurrent.futures import ThreadPoolExecutor

import requests
from django.conf import settings
from django.core.cache import cache
from requests.adapters import HTTPAdapter

logger = logging.getLogger(__name__)

_http_session = requests.Session()
_adapter = HTTPAdapter(pool_connections=10, pool_maxsize=10)
_http_session.mount("https://", _adapter)
_http_session.mount("http://", _adapter)

# (conexão, leitura) em segundos — comporta latência externa e download dos ícones em Base64
_TIMEOUT_PADRAO = (10, 25)


class ZabbixAPIError(Exception):
    pass


def _zabbix_rpc(method: str, params: dict, timeout: float | tuple = _TIMEOUT_PADRAO):
    """Executa uma chamada JSON-RPC autenticada na API do Zabbix reaproveitando a conexão."""
    if not getattr(settings, "ZABBIX_API_TOKEN", ""):
        raise ZabbixAPIError("Integração com o Zabbix não configurada.")

    headers = {
        "Content-Type": "application/json-rpc",
        "Authorization": f"Bearer {settings.ZABBIX_API_TOKEN}",
    }
    payload = {
        "jsonrpc": "2.0",
        "method": method,
        "params": params,
        "id": 1,
    }

    try:
        response = _http_session.post(
            settings.ZABBIX_URL,
            json=payload,
            headers=headers,
            timeout=timeout,
        )
        response.raise_for_status()
        data = response.json()
    except requests.Timeout as exc:
        logger.warning("Timeout no Zabbix (%s): %s", method, exc)
        raise ZabbixAPIError(
            "O Zabbix demorou a responder. Tente novamente em instantes."
        ) from exc
    except requests.RequestException as exc:
        logger.warning("Falha de comunicação com o Zabbix (%s): %s", method, exc)
        raise ZabbixAPIError(
            "Não foi possível comunicar com o Zabbix no momento. Tente novamente em instantes."
        ) from exc

    if "error" in data:
        err = data["error"]
        raise ZabbixAPIError(
            f"Erro Zabbix ({err.get('code')}): {err.get('data') or err.get('message')}"
        )

    return data.get("result")


def _trigger_sem_internet(trigger: dict) -> bool:
    """Retorna True apenas se a trigger indicar perda total de ping (sem internet)."""
    itens = trigger.get("items") or []
    for item in itens:
        chave = (item.get("key_") or "").strip().lower()
        if chave == "icmpping" or chave.startswith("icmpping["):
            return True
        if chave == "icmppingloss" or chave.startswith("icmppingloss["):
            try:
                return float(item.get("lastvalue", 0)) >= 100.0
            except (TypeError, ValueError):
                return False
        if chave == "icmppingsec" or chave.startswith("icmppingsec["):
            return False

    desc = (trigger.get("description") or "").lower()
    if not desc:
        return False

    ignorar = (
        "response time",
        "tempo de resposta",
        "latencia",
        "latência",
        "ping loss",
        "perda de pacote",
    )
    if any(t in desc for t in ignorar):
        return False

    termos_offline = (
        "unavailable by icmp",
        "sem internet",
        "sem conexao",
        "sem conexão",
        "host indisponivel",
        "host indisponível",
        "unreachable",
        "offline",
    )
    return any(termo in desc for termo in termos_offline)


def _obter_icones_base64(icon_ids: set[str]) -> dict[str, str]:
    """Busca as imagens PNG dos ícones do mapa e mantém em cache por 24h."""
    icon_ids = {i for i in icon_ids if i and i != "0"}
    if not icon_ids:
        return {}

    cache_key = "zabbix_map_icons_" + "_".join(sorted(icon_ids))
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    imagens = _zabbix_rpc(
        "image.get",
        {
            "imageids": list(icon_ids),
            "output": ["imageid", "name"],
            "select_image": True,
        },
    )

    mapa_icones = {
        img["imageid"]: f"data:image/png;base64,{img['image']}"
        for img in imagens or []
        if img.get("image")
    }
    cache.set(cache_key, mapa_icones, timeout=86400)
    return mapa_icones


def _buscar_hosts(host_ids: set[str]) -> list[dict]:
    if not host_ids:
        return []
    return _zabbix_rpc(
        "host.get",
        {
            "hostids": list(host_ids),
            "output": ["hostid", "host", "name", "status", "maintenance_status"],
            "selectInterfaces": ["ip", "dns", "main"],
        },
    )


def _buscar_triggers(host_ids: set[str]) -> list[dict]:
    if not host_ids:
        return []
    return _zabbix_rpc(
        "trigger.get",
        {
            "hostids": list(host_ids),
            "output": ["triggerid", "description", "priority", "lastchange"],
            "selectHosts": ["hostid"],
            "selectItems": ["key_", "lastvalue"],
            "filter": {"value": 1},
            "min_severity": 2,
            "monitored": True,
            "skipDependent": True,
            "sortfield": "priority",
            "sortorder": "DESC",
        },
    )


def obter_dados_mapa(sysmapid: str | None = None, forcar_atualizacao: bool = False) -> dict:
    """Retorna toda a topologia, ícones e status em tempo real do mapa."""
    map_id = str(sysmapid or settings.ZABBIX_MAP_ID)
    cache_key = f"zabbix_mapa_dados_{map_id}"
    refresh_key = f"{cache_key}_refresh"

    # Atualização forçada limitada a 1 a cada 5s: impede burlar o cache em massa.
    forcar = forcar_atualizacao and not cache.get(refresh_key)

    if not forcar:
        cached = cache.get(cache_key)
        if cached is not None:
            return cached

    # 1. Busca estrutura do mapa (dimensões, nós e enlaces)
    mapas = _zabbix_rpc(
        "map.get",
        {
            "sysmapids": [map_id],
            "output": ["sysmapid", "name", "width", "height", "backgroundid"],
            "selectSelements": "extend",
            "selectLinks": "extend",
        },
    )

    if not mapas:
        raise ZabbixAPIError(f"Mapa com sysmapid={map_id} não encontrado ou sem permissão.")

    mapa = mapas[0]
    selements = mapa.get("selements", [])
    links = mapa.get("links", [])

    # 2. Coleta IDs de hosts e ícones referenciados no mapa
    host_ids = set()
    icon_ids = set()

    if mapa.get("backgroundid") and mapa["backgroundid"] != "0":
        icon_ids.add(mapa["backgroundid"])

    for el in selements:
        for campo_icone in ("iconid_off", "iconid_on", "iconid_maintenance", "iconid_disabled"):
            if el.get(campo_icone) and el[campo_icone] != "0":
                icon_ids.add(el[campo_icone])

        # elementtype "0" = Host
        if str(el.get("elementtype")) == "0":
            for item in el.get("elements", []):
                if item.get("hostid"):
                    host_ids.add(item["hostid"])

    # 3. Busca hosts, triggers e ícones em paralelo para acelerar o carregamento
    with ThreadPoolExecutor(max_workers=3) as executor:
        fut_hosts = executor.submit(_buscar_hosts, host_ids)
        fut_triggers = executor.submit(_buscar_triggers, host_ids)
        fut_icones = executor.submit(_obter_icones_base64, icon_ids)

        hosts = fut_hosts.result() or []
        triggers = fut_triggers.result() or []
        icones = fut_icones.result() or {}

    # 4. Organiza detalhes dos hosts (nome visível, IP e manutenção)
    hosts_info = {}
    for h in hosts:
        interfaces = h.get("interfaces", [])
        ip_principal = next((i["ip"] for i in interfaces if i.get("main") == "1"), "")
        if not ip_principal and interfaces:
            ip_principal = interfaces[0].get("ip", "")

        hosts_info[h["hostid"]] = {
            "hostid": h["hostid"],
            "nome": h.get("name") or h.get("host"),
            "ip": ip_principal,
            "desabilitado": h.get("status") == "1",
            "manutencao": h.get("maintenance_status") == "1",
        }

    # 5. Filtra triggers ativas apenas de perda de ping/internet (ignora portas de switch)
    problemas_por_host: dict[str, list[dict]] = {}
    triggers_ativas_ids: dict[str, dict] = {}

    for tr in triggers:
        if not _trigger_sem_internet(tr):
            continue

        triggers_ativas_ids[tr["triggerid"]] = tr
        for h in tr.get("hosts", []):
            problemas_por_host.setdefault(h["hostid"], []).append(
                {
                    "triggerid": tr["triggerid"],
                    "descricao": tr["description"],
                    "severidade": int(tr.get("priority", 0)),
                }
            )

    # 6. Monta os nós formatados para o frontend
    elementos_formatados = []
    for el in selements:
        tipo = str(el.get("elementtype"))
        host_data = None
        problemas = []
        status_geral = "ok"  # ok | problem | maintenance | disabled | info
        severidade_max = 0
        icone_atual_id = el.get("iconid_off")

        if tipo == "0" and el.get("elements"):
            hid = el["elements"][0].get("hostid")
            host_data = hosts_info.get(hid)
            problemas = problemas_por_host.get(hid, [])

            if host_data:
                if host_data["desabilitado"]:
                    status_geral = "disabled"
                    icone_atual_id = el.get("iconid_disabled") or icone_atual_id
                elif host_data["manutencao"]:
                    status_geral = "maintenance"
                    icone_atual_id = el.get("iconid_maintenance") or icone_atual_id
                elif problemas:
                    status_geral = "problem"
                    severidade_max = max(p["severidade"] for p in problemas)
                    icone_atual_id = el.get("iconid_on") or icone_atual_id
        elif tipo == "4":
            status_geral = "info"

        # Resolve macros comuns do Zabbix no texto do rótulo
        label = el.get("label") or ""
        if host_data:
            label = (
                label.replace("{HOST.NAME}", host_data["nome"])
                .replace("{HOSTNAME}", host_data["nome"])
                .replace("{HOST.IP}", host_data["ip"])
                .replace("{IPADDRESS}", host_data["ip"])
            )

        elementos_formatados.append(
            {
                "id": el["selementid"],
                "tipo": tipo,
                "label": label,
                "x": int(el.get("x", 0)),
                "y": int(el.get("y", 0)),
                "icone": icones.get(icone_atual_id, ""),
                "status": status_geral,
                "severidade": severidade_max,
                "host": host_data,
                "problemas": problemas,
            }
        )

    # 7. Monta os enlaces (linhas entre os equipamentos)
    links_formatados = []
    for lk in links:
        cor = f"#{lk.get('color', '00CC00')}"
        drawtype = str(lk.get("drawtype", "0"))
        em_alerta = False

        for lt in lk.get("linktriggers", []):
            if lt.get("triggerid") in triggers_ativas_ids:
                cor = f"#{lt.get('color', 'DD0000')}"
                drawtype = str(lt.get("drawtype", drawtype))
                em_alerta = True
                break

        links_formatados.append(
            {
                "id": lk["linkid"],
                "origem": lk["selementid1"],
                "destino": lk["selementid2"],
                "cor": cor,
                "drawtype": drawtype,
                "label": lk.get("label", ""),
                "em_alerta": em_alerta,
            }
        )

    resultado = {
        "nome": mapa.get("name", "Mapa de Rede"),
        "largura": int(mapa.get("width", 1000)),
        "altura": int(mapa.get("height", 650)),
        "fundo": icones.get(mapa.get("backgroundid"), ""),
        "elementos": elementos_formatados,
        "links": links_formatados,
    }

    cache.set(cache_key, resultado, timeout=45)
    if forcar:
        cache.set(refresh_key, 1, timeout=5)
    return resultado


def testar_ping_host(hostid: str) -> dict:
    """Executa um teste de ping no host através do servidor Zabbix e consulta métricas ICMP."""
    if not hostid:
        raise ZabbixAPIError("ID do host não informado.")

    saida_ping = None
    aviso_script = None

    # 1. Tenta disparar o script nativo "Ping" direto do servidor Zabbix (tempo real)
    try:
        scripts = _zabbix_rpc(
            "script.get",
            {
                "hostids": [str(hostid)],
                "output": ["scriptid", "name"],
                "search": {"name": "Ping"},
            },
        )
        if scripts:
            script_ping = next(
                (s for s in scripts if s.get("name", "").strip().lower() == "ping"),
                scripts[0],
            )
            execucao = _zabbix_rpc(
                "script.execute",
                {
                    "scriptid": script_ping["scriptid"],
                    "hostid": str(hostid),
                },
                timeout=(10, 25),
            )
            if isinstance(execucao, dict) and execucao.get("response") == "success":
                saida_ping = (execucao.get("value") or "").strip()
    except ZabbixAPIError as exc:
        aviso_script = str(exc)

    # 2. Consulta também os últimos dados de monitoramento ICMP (status, latência e perda)
    itens = _zabbix_rpc(
        "item.get",
        {
            "hostids": [str(hostid)],
            "output": ["itemid", "name", "key_", "lastvalue", "lastclock", "units"],
            "search": {"key_": "icmpping"},
            "monitored": True,
        },
    )

    metricas = {}
    for item in itens or []:
        chave = (item.get("key_") or "").strip().lower()
        valor = item.get("lastvalue")
        if valor is None:
            continue

        if chave == "icmpping" or chave.startswith("icmpping["):
            metricas["ativo"] = str(valor) == "1"
        elif chave == "icmppingsec" or chave.startswith("icmppingsec["):
            try:
                ms = float(valor) * 1000 if item.get("units") == "s" else float(valor)
                metricas["latencia_ms"] = round(ms, 2)
            except ValueError:
                pass
        elif chave == "icmppingloss" or chave.startswith("icmppingloss["):
            try:
                metricas["perda_pct"] = round(float(valor), 1)
            except ValueError:
                pass

    if not saida_ping and not metricas:
        raise ZabbixAPIError(
            aviso_script or "Não foi possível executar o ping nem localizar itens ICMP neste host."
        )

    return {
        "saida_terminal": saida_ping,
        "metricas": metricas,
        "modo": "tempo_real" if saida_ping else "monitoramento_icmp",
    }
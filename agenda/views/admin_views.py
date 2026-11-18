import copy
import json
import logging
import unicodedata
from collections import defaultdict
from io import StringIO
from datetime import date, datetime, timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.management import call_command
from django.db import transaction
from django.db.models import Q, Case, When, Value, IntegerField, Count, Prefetch, Max
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.text import slugify
from django.urls import reverse
from django.views.decorators.http import require_POST

from agenda.assessoramento import garantir_opcoes_padrao
from agenda.forms import TipoAtividadeForm
from agenda.models import (
    Atividade,
    TipoAtividade,
    LogSistema,
    OpcaoAssessoramento,
    RespostaAssessoramento,
    CategoriaTutorial,
    TutorialModulo,
    ProgressoTutorial,
    garantir_tutoriais_iniciais,
)
from agenda.relatorios import dias_uteis, gerar_xlsx
from agenda.utils import registrar_log, e_administrador, limites_mes, parse_mes
from funcionarios.models import Funcionario, Atribuicao

logger = logging.getLogger(__name__)


@user_passes_test(e_administrador, login_url="login")
def exportar_backup_json(request):
    """Gera um arquivo JSON contendo o backup completo de todas as tabelas do sistema."""
    out = StringIO()
    
    call_command(
        'dumpdata',
        exclude=[
            'contenttypes',
            'auth.permission',
            'sessions.session',
            'admin.logentry',
        ],
        stdout=out,
        use_natural_foreign_keys=True,
        use_natural_primary_keys=True
    )

    data_formatada = timezone.localtime().strftime("%Y_%m_%d_%H%M")
    nome_arquivo = f"backup_completo_gte_{data_formatada}.json"

    resposta = HttpResponse(out.getvalue(), content_type="application/json; charset=utf-8")
    resposta["Content-Disposition"] = f'attachment; filename="{nome_arquivo}"'

    registrar_log(
        request.user,
        LogSistema.ACTION_CRIACAO,
        "Backup",
        "Efetuou o download do backup completo do banco de dados em JSON"
    )
    return resposta


def _iniciais_mapa(nome):
    """Primeira letra do primeiro nome + primeira letra do último sobrenome."""
    partes = [p for p in (nome or "").split() if p]
    if not partes:
        return "GT"
    if len(partes) == 1:
        return partes[0][:2].upper()
    return f"{partes[0][0]}{partes[-1][0]}".upper()


def _normalizar_busca(*textos):
    """Junta os textos, remove acentos e põe em minúsculas (busca no navegador)."""
    bruto = " ".join(t for t in textos if t)
    sem_acento = unicodedata.normalize("NFD", bruto)
    return "".join(c for c in sem_acento if unicodedata.category(c) != "Mn").lower()


# ---------------------------------------------------------------- helpers ---

def _resolver_atribuicoes(nomes):
    """Atribuições únicas para os nomes dados (cria as que faltam).
    1 SELECT em lote; get_or_create só para nomes sem match exato — assim a
    collation case-insensitive do SQL Server nunca gera INSERT duplicado."""
    limpos = list(dict.fromkeys(n.strip() for n in nomes if n and n.strip()))
    if not limpos:
        return []
    existentes = {a.nome: a for a in Atribuicao.objects.filter(nome__in=limpos)}
    resultado = {}
    for nome in limpos:
        obj = existentes.get(nome) or Atribuicao.objects.get_or_create(nome=nome)[0]
        resultado[obj.pk] = obj
    return list(resultado.values())


def _sincronizar_admin(funcionario, is_admin):
    """Aplica is_staff/is_superuser no usuário vinculado só se algo mudou."""
    user_obj = getattr(funcionario, "user", None)
    if user_obj and (user_obj.is_staff != is_admin or user_obj.is_superuser != is_admin):
        user_obj.is_staff = is_admin
        user_obj.is_superuser = is_admin
        user_obj.save(update_fields=["is_staff", "is_superuser"])


def _int_ou_none(valor):
    return int(valor) if valor and str(valor).isdigit() else None


def _tutoriais_leves():
    """Todos os módulos ordenados, SEM carregar os JSONs pesados (guia/simulador)."""
    return list(TutorialModulo.objects.only("id", "numero", "ativo").order_by("numero", "id"))


def _ids_da_ordem(raw):
    raw = (raw or "").strip()
    try:
        if raw.startswith("["):
            return [int(x) for x in json.loads(raw)]
        return [int(x) for x in raw.split(",") if x.strip().isdigit()]
    except (ValueError, TypeError):
        return []


# ------------------------------------------------------- atribuições/equipe ---

@login_required(login_url="login")
def atribuicoes_equipe(request):
    """
    Mapa de atribuições (Por pessoa / Por atribuição + Busca Unificada).
    3 queries (era 5): funcionários + M2M, e atribuições. Os responsáveis de
    cada atribuição saem dos próprios funcionários já carregados.
    """
    funcionarios = list(
        Funcionario.objects.filter(ativo=True)
        .exclude(cargo__icontains="Tecsystem")
        .exclude(nome__iexact="GTE")
        .order_by("nome")
        .prefetch_related(
            Prefetch("atribuicoes", queryset=Atribuicao.objects.order_by("nome"))
        )
    )
    atribuicoes = list(Atribuicao.objects.order_by("nome"))

    pessoas = []
    responsaveis_por_atrib = defaultdict(list)  # preserva a ordem alfabética dos funcionários
    for f in funcionarios:
        turno_label = f.get_turno_display()
        iniciais = _iniciais_mapa(f.nome)
        cargo = f.cargo or "Membro GTE"
        nomes = []
        for a in f.atribuicoes.all():
            nomes.append(a.nome)
            responsaveis_por_atrib[a.pk].append({
                "nome": f.nome,
                "turno": f.turno,
                "turno_label": turno_label,
                "iniciais": iniciais,
            })
        pessoas.append({
            "pk": f.pk,
            "nome": f.nome,
            "cargo": cargo,
            "turno": f.turno,
            "turno_label": turno_label,
            "iniciais": iniciais,
            "atribuicoes": nomes,
            "qtd": len(nomes),
            "search_perfil": _normalizar_busca(f.nome, cargo, turno_label),
            "search": _normalizar_busca(f.nome, cargo, turno_label, *nomes),
        })

    cards_atribuicao = []
    for a in atribuicoes:
        responsaveis = responsaveis_por_atrib.get(a.pk, [])
        cards_atribuicao.append({
            "pk": a.pk,
            "nome": a.nome,
            "responsaveis": responsaveis,
            "qtd": len(responsaveis),
            "search_nome": _normalizar_busca(a.nome),
            "search": _normalizar_busca(
                a.nome,
                *[r["nome"] for r in responsaveis],
                *[r["turno_label"] for r in responsaveis],
            ),
        })

    contexto = {
        "pessoas": pessoas,
        "atribuicoes": cards_atribuicao,
        "total_membros": len(pessoas),
        "total_atribuicoes": len(cards_atribuicao),
        "query": request.GET.get("q", "").strip(),
        "pagina_atual": "atribuicoes",
        "e_admin": e_administrador(request.user),
    }
    return render(request, "agenda/atribuicoes.html", contexto)


@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
def editar_atribuicao(request, pk):
    funcionario = get_object_or_404(Funcionario, pk=pk)

    if request.method == "POST":
        funcionario.cargo = request.POST.get("cargo", "").strip()
        funcionario.atribuicoes.set(
            _resolver_atribuicoes(request.POST.get("atribuicoes", "").split(","))
        )
        funcionario.save()

        registrar_log(
            request.user,
            LogSistema.ACTION_EDICAO,
            "Atribuições de Funcionário",
            f"Atualizou as atribuições/cargo de {funcionario.nome}"
        )
        return redirect(f"{reverse('atribuicoes_equipe')}#pessoa-{funcionario.pk}")

    todas_atribuicoes = Atribuicao.objects.values_list("nome", flat=True).order_by("nome")

    contexto = {
        "funcionario": funcionario,
        "atribuicoes_atuais_str": ", ".join(funcionario.lista_atribuicoes),
        "atribuicoes_sugeridas": list(todas_atribuicoes)
    }

    return render(request, "agenda/atribuicao_form.html", contexto)


@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
def gerenciar_atribuicoes(request):
    """View para o Administrador criar, editar, vincular servidores e excluir tags globais de Atribuição"""
    if request.method != "POST":
        return redirect("painel_admin")

    acao = request.POST.get("acao")

    if acao == "criar":
        nome = request.POST.get("nome", "").strip()
        if nome:
            _, criada = Atribuicao.objects.get_or_create(nome=nome)
            if criada:
                registrar_log(request.user, LogSistema.ACTION_CRIACAO, "Atribuição Global", f"Criou a atribuição '{nome}'")
                messages.success(request, f"Atribuição '{nome}' criada com sucesso!")

    elif acao == "editar":
        atribuicao_id = request.POST.get("atribuicao_id")
        novo_nome = request.POST.get("novo_nome", "").strip()
        if atribuicao_id and novo_nome:
            atrib = get_object_or_404(Atribuicao, pk=atribuicao_id)
            nome_antigo = atrib.nome
            # nome é unique: sem esta checagem, renomear para um nome existente dava erro 500
            if Atribuicao.objects.exclude(pk=atrib.pk).filter(nome=novo_nome).exists():
                messages.error(request, f"Já existe uma atribuição chamada '{novo_nome}'.")
            else:
                atrib.nome = novo_nome
                atrib.save()
                registrar_log(request.user, LogSistema.ACTION_EDICAO, "Atribuição Global", f"Renomeou atribuição '{nome_antigo}' para '{novo_nome}'")
                messages.success(request, f"Atribuição '{nome_antigo}' renomeada para '{novo_nome}' em todos os funcionários!")

    elif acao == "vincular_funcionarios":
        atribuicao_id = request.POST.get("atribuicao_id")
        if atribuicao_id:
            atrib = get_object_or_404(Atribuicao, pk=atribuicao_id)
            func_ids = [int(fid) for fid in request.POST.getlist("funcionarios") if fid.isdigit()]
            validos = list(Funcionario.objects.filter(pk__in=func_ids).values_list("pk", flat=True))
            atrib.funcionarios.set(validos)
            registrar_log(
                request.user,
                LogSistema.ACTION_EDICAO,
                "Atribuição Global",
                f"Atualizou os servidores vinculados à atribuição '{atrib.nome}' ({len(validos)} servidor(es))"
            )
            messages.success(request, f"Servidores da atribuição '{atrib.nome}' atualizados com sucesso!")

    elif acao == "excluir":
        atribuicao_id = request.POST.get("atribuicao_id")
        if atribuicao_id:
            atrib = get_object_or_404(Atribuicao, pk=atribuicao_id)
            nome = atrib.nome
            atrib.delete()
            registrar_log(request.user, LogSistema.ACTION_EXCLUSAO, "Atribuição Global", f"Excluiu a atribuição '{nome}'")
            messages.success(request, f"Atribuição '{nome}' excluída do sistema.")

    return redirect(f"{reverse('painel_admin')}#atribuicoes")


# ------------------------------------------------------------ painel_admin ---

@user_passes_test(e_administrador, login_url="login")
def painel_admin(request):
    logs = list(
        LogSistema.objects.select_related("usuario").order_by("-id")[:50]
    )

    funcionarios = list(
        Funcionario.objects.annotate(
            prioridade=Case(
                When(nome__iexact="GTE", then=Value(0)),
                default=Value(1),
                output_field=IntegerField(),
            )
        ).order_by("prioridade", "nome")
    )

    tipos_atividades = list(TipoAtividade.objects.order_by("nome"))

    # Sem Count()/GROUP BY: a contagem sai do prefetch (que o template já usa).
    # only("id", "nome") — o template só lê pk e nome dos vinculados.
    todas_atribuicoes = list(
        Atribuicao.objects.order_by("nome").prefetch_related(
            Prefetch("funcionarios", queryset=Funcionario.objects.only("id", "nome"))
        )
    )
    for atrib in todas_atribuicoes:
        atrib.qtd_funcionarios = len(atrib.funcionarios.all())

    funcionarios_atribuiveis = [
        f for f in funcionarios
        if f.ativo and f.nome.upper() != "GTE" and "tecsystem" not in (f.cargo or "").lower()
    ]

    hoje = timezone.localdate()
    primeiro_dia, ultimo_dia = limites_mes(hoje.replace(day=1))

    garantir_opcoes_padrao()
    opcoes_assessoramento = list(OpcaoAssessoramento.objects.order_by("ordem", "nome"))
    respostas_assessoramento_mes = list(
        RespostaAssessoramento.objects.filter(data__range=(primeiro_dia, ultimo_dia))
        .select_related("usuario")
        .order_by("-data", "-criado_em")
    )

    garantir_tutoriais_iniciais()
    tutoriais_admin = [
        {
            "obj": mod,
            "qtd_passos": len((mod.guia or {}).get("passos", [])),
            "qtd_etapas": len((mod.simulador or {}).get("etapas", [])),
        }
        for mod in TutorialModulo.objects.select_related("categoria").order_by("numero", "id")
    ]
    # O template faz `cat.tutoriais.count` por categoria (N+1). Com este prefetch
    # leve (só id/categoria) o .count() usa o cache — 1 query em vez de N.
    categorias_tutoriais = list(
        CategoriaTutorial.objects.order_by("ordem", "id").prefetch_related(
            Prefetch("tutoriais", queryset=TutorialModulo.objects.only("id", "categoria"))
        )
    )

    mensagens_assessoramento = [
        m for m in messages.get_messages(request)
        if "assessoramento" in (m.extra_tags or "").split()
    ]

    contexto = {
        "logs": logs,
        "funcionarios": funcionarios,
        "funcionarios_atribuiveis": funcionarios_atribuiveis,
        "tipos_atividades": tipos_atividades,
        "atribuicoes": todas_atribuicoes,
        "total_funcionarios": len(funcionarios),
        "total_atribuicoes": len(todas_atribuicoes),
        "opcoes_origem": [o for o in opcoes_assessoramento if o.categoria == OpcaoAssessoramento.CATEGORIA_ORIGEM],
        "opcoes_demanda": [o for o in opcoes_assessoramento if o.categoria == OpcaoAssessoramento.CATEGORIA_DEMANDA],
        "respostas_assessoramento_mes": respostas_assessoramento_mes,
        "total_respostas_assessoramento": len(respostas_assessoramento_mes),
        "mensagens_assessoramento": mensagens_assessoramento,
        "tutoriais_admin": tutoriais_admin,
        "categorias_tutoriais": categorias_tutoriais,
        "pagina_atual": "painel_admin",
    }
    return render(request, "agenda/painel/painel_admin.html", contexto)


# ==============================================================================
# GESTÃO DE TUTORIAIS NO PAINEL ADMIN
# ==============================================================================

def _reordenar_tutoriais_ativos_primeiro(modulos_ordenados=None):
    """Mantém os módulos ativos numerados em sequência (1, 2, 3...) e os ocultos ao final.
    1 query leve (era 2 queries carregando os JSONs inteiros)."""
    if modulos_ordenados is None:
        modulos_ordenados = _tutoriais_leves()
    ativos = [m for m in modulos_ordenados if m.ativo]
    ocultos = [m for m in modulos_ordenados if not m.ativo]

    alterados = []
    for pos, m in enumerate(ativos + ocultos, start=1):
        if m.numero != pos:
            m.numero = pos
            alterados.append(m)
    if alterados:
        TutorialModulo.objects.bulk_update(alterados, ["numero"])


def _gerar_slug_unico_tutorial(base_texto, instance_pk=None):
    """1 query (era 1 exists() por tentativa de sufixo)."""
    base = slugify(base_texto) or "modulo"
    qs = TutorialModulo.objects.filter(slug__startswith=base)
    if instance_pk:
        qs = qs.exclude(pk=instance_pk)
    usados = set(qs.values_list("slug", flat=True))

    slug, contador = base, 2
    while slug in usados:
        slug = f"{base}-{contador}"
        contador += 1
    return slug


def _processar_post_tutorial(request, modulo=None):
    titulo = (request.POST.get("titulo") or "").strip()
    if not titulo:
        raise ValueError("O título do módulo é obrigatório.")

    slug_informado = (request.POST.get("slug") or "").strip()
    slug = _gerar_slug_unico_tutorial(
        slug_informado or titulo,
        instance_pk=modulo.pk if modulo else None,
    )

    try:
        numero = max(1, int(request.POST.get("numero") or 1))
    except ValueError:
        numero = 1

    categoria_id = request.POST.get("categoria")
    categoria = get_object_or_404(CategoriaTutorial, pk=categoria_id)

    subtitulo = (request.POST.get("subtitulo") or "").strip()
    resumo = (request.POST.get("resumo") or "").strip()
    icone = (request.POST.get("icone") or "bi-journal-bookmark").strip()
    nivel = (request.POST.get("nivel") or "Nível 1 • Triagem e Rotina").strip()
    tempo_estimado = (request.POST.get("tempo_estimado") or "20 min").strip()
    ativo = request.POST.get("ativo") == "on"

    tags_raw = request.POST.get("tags") or ""
    tags = [t.strip().lower() for t in tags_raw.split(",") if t.strip()]

    try:
        guia = json.loads(request.POST.get("guia_json") or "{}")
        simulador = json.loads(request.POST.get("simulador_json") or "{}")
    except json.JSONDecodeError:
        raise ValueError("Erro ao interpretar a estrutura do Guia ou do Simulador.")

    passos = guia.get("passos") or []
    for idx, passo in enumerate(passos, start=1):
        passo["numero"] = idx

    etapas = simulador.get("etapas") or []
    for idx, etapa in enumerate(etapas, start=1):
        etapa["id"] = idx

    guia = {
        "objetivo": (guia.get("objetivo") or "").strip(),
        "passos": passos,
    }
    simulador["etapas"] = etapas

    slug_anterior = modulo.slug if modulo else None

    if modulo is None:
        modulo = TutorialModulo.objects.create(
            numero=numero,
            slug=slug,
            titulo=titulo,
            subtitulo=subtitulo,
            resumo=resumo,
            categoria=categoria,
            icone=icone,
            nivel=nivel,
            tempo_estimado=tempo_estimado,
            tags=tags,
            guia=guia,
            simulador=simulador,
            ativo=ativo,
        )
        registrar_log(
            request.user,
            LogSistema.ACTION_CRIACAO,
            "Tutorial",
            f"Criou o módulo de tutorial '{modulo.titulo}'",
        )
    else:
        modulo.numero = numero
        modulo.slug = slug
        modulo.titulo = titulo
        modulo.subtitulo = subtitulo
        modulo.resumo = resumo
        modulo.categoria = categoria
        modulo.icone = icone
        modulo.nivel = nivel
        modulo.tempo_estimado = tempo_estimado
        modulo.tags = tags
        modulo.guia = guia
        modulo.simulador = simulador
        modulo.ativo = ativo
        modulo.save()

        if slug_anterior and slug_anterior != slug:
            ProgressoTutorial.objects.filter(tutorial_slug=slug_anterior).update(tutorial_slug=slug)

        registrar_log(
            request.user,
            LogSistema.ACTION_EDICAO,
            "Tutorial",
            f"Editou o módulo de tutorial '{modulo.titulo}'",
        )

    _reordenar_tutoriais_ativos_primeiro()
    modulo.refresh_from_db(fields=["numero"])
    return modulo


@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
def tutorial_criar(request):
    garantir_tutoriais_iniciais()
    categorias = CategoriaTutorial.objects.all()

    if not categorias:
        CategoriaTutorial.objects.create(
            nome="Sistemas & Chamados",
            slug="sistemas-chamados",
            icone="bi-headset",
            ordem=1,
        )
        categorias = CategoriaTutorial.objects.all()

    proximo_num = TutorialModulo.objects.filter(ativo=True).count() + 1

    guia_inicial = {
        "objetivo": "",
        "passos": [
            {
                "numero": 1,
                "titulo": "",
                "descricao": "",
                "itens": [],
            }
        ],
    }
    simulador_inicial = {
        "cliente_nome": "",
        "cliente_cargo": "",
        "cliente_unidade": "",
        "cliente_avatar_iniciais": "",
        "canal": "WhatsApp GTE",
        "canal_icone": "bi-whatsapp",
        "tipo_interlocutor": "externo",
        "momento": "",
        "mensagem_inicial": "",
        "mensagem_tipo": "fala",
        "contexto_extra": "",
        "etapas": [
            {
                "id": 1,
                "titulo": "",
                "situacao": "",
                "opcoes": [
                    {"texto": "", "correta": True, "feedback": "", "reacao_cliente": ""},
                    {"texto": "", "correta": False, "feedback": ""},
                ],
            }
        ],
    }

    if request.method == "POST":
        try:
            modulo = _processar_post_tutorial(request)
            messages.success(request, f'Módulo "{modulo.titulo}" criado com sucesso!')
            if request.POST.get("continuar_editando"):
                return redirect("tutorial_editar", pk=modulo.pk)
            return redirect(f"{reverse('painel_admin')}#tutoriais")
        except ValueError as e:
            messages.error(request, str(e))

    return render(request, "agenda/painel/tutorial_form.html", {
        "modo": "criar",
        "modulo": None,
        "categorias": categorias,
        "proximo_num": proximo_num,
        "tags_texto": "",
        "guia_inicial": guia_inicial,
        "simulador_inicial": simulador_inicial,
        "pagina_atual": "painel_admin",
    })


@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
def tutorial_editar(request, pk):
    garantir_tutoriais_iniciais()
    modulo = get_object_or_404(TutorialModulo, pk=pk)
    categorias = CategoriaTutorial.objects.all()

    if request.method == "POST":
        try:
            modulo = _processar_post_tutorial(request, modulo=modulo)
            messages.success(request, f'Módulo "{modulo.titulo}" atualizado com sucesso!')
            if request.POST.get("continuar_editando"):
                return redirect("tutorial_editar", pk=modulo.pk)
            return redirect(f"{reverse('painel_admin')}#tutoriais")
        except ValueError as e:
            messages.error(request, str(e))

    return render(request, "agenda/painel/tutorial_form.html", {
        "modo": "editar",
        "modulo": modulo,
        "categorias": categorias,
        "proximo_num": modulo.numero,
        "tags_texto": ", ".join(modulo.tags or []),
        "guia_inicial": modulo.guia or {"objetivo": "", "passos": []},
        "simulador_inicial": modulo.simulador or {"etapas": []},
        "pagina_atual": "painel_admin",
    })


@user_passes_test(e_administrador, login_url="login")
@require_POST
@transaction.atomic
def gerenciar_tutoriais_admin(request):
    acao = request.POST.get("acao")
    is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"
    url_destino = f"{reverse('painel_admin')}#tutoriais"

    # garantir_tutoriais_iniciais() removido daqui: painel_admin já semeia antes
    # de renderizar qualquer botão que dispare estas ações.

    if acao == "reordenar":
        ids = _ids_da_ordem(request.POST.get("ordem_ids"))
        if ids:
            todos = _tutoriais_leves()  # 1 query (eram 2, com JSON completo)
            mapa = {m.pk: m for m in todos}
            vistos = set(ids)
            ordenados = [mapa[pk] for pk in dict.fromkeys(ids) if pk in mapa]  # sem duplicados
            restantes = [m for m in todos if m.pk not in vistos]
            _reordenar_tutoriais_ativos_primeiro(ordenados + restantes)

        if is_ajax:
            return JsonResponse({"ok": True})
        messages.success(request, "Ordem dos módulos atualizada.")

    elif acao in ("subir", "descer"):
        modulo = get_object_or_404(TutorialModulo.objects.only("id"), pk=request.POST.get("modulo_id"))
        todos = _tutoriais_leves()
        idx = next((i for i, m in enumerate(todos) if m.pk == modulo.pk), None)
        if idx is not None:
            alvo_idx = idx - 1 if acao == "subir" else idx + 1
            if 0 <= alvo_idx < len(todos):
                todos[idx], todos[alvo_idx] = todos[alvo_idx], todos[idx]
                _reordenar_tutoriais_ativos_primeiro(todos)
                if not is_ajax:
                    messages.success(request, "Ordem dos módulos atualizada.")
        if is_ajax:
            return JsonResponse({"ok": True})

    elif acao == "alternar":
        modulo = get_object_or_404(TutorialModulo.objects.only("id", "titulo", "ativo"), pk=request.POST.get("modulo_id"))
        modulo.ativo = not modulo.ativo
        modulo.save(update_fields=["ativo"])
        _reordenar_tutoriais_ativos_primeiro()
        estado = "exibido" if modulo.ativo else "ocultado"
        messages.success(request, f'Módulo "{modulo.titulo}" {estado}.')
        registrar_log(
            request.user,
            LogSistema.ACTION_EDICAO,
            "Tutorial",
            f"{estado.capitalize()} o módulo '{modulo.titulo}'",
        )

    elif acao == "duplicar":
        orig = get_object_or_404(TutorialModulo, pk=request.POST.get("modulo_id"))
        proximo_num = (TutorialModulo.objects.aggregate(Max("numero"))["numero__max"] or 0) + 1
        copia = TutorialModulo.objects.create(
            numero=proximo_num,
            slug=_gerar_slug_unico_tutorial(f"{orig.slug}-copia"),
            titulo=f"{orig.titulo} (Cópia)",
            subtitulo=orig.subtitulo,
            resumo=orig.resumo,
            categoria=orig.categoria,
            icone=orig.icone,
            nivel=orig.nivel,
            tempo_estimado=orig.tempo_estimado,
            tags=list(orig.tags or []),
            guia=copy.deepcopy(orig.guia or {}),
            simulador=copy.deepcopy(orig.simulador or {}),
            ativo=False,
        )
        _reordenar_tutoriais_ativos_primeiro()
        messages.success(request, f'Cópia criada como "{copia.titulo}" (oculta até você revisar).')
        registrar_log(
            request.user,
            LogSistema.ACTION_CRIACAO,
            "Tutorial",
            f"Duplicou o módulo '{orig.titulo}'",
        )

    elif acao == "excluir":
        modulo = get_object_or_404(TutorialModulo.objects.only("id", "titulo"), pk=request.POST.get("modulo_id"))
        titulo = modulo.titulo
        modulo.delete()
        _reordenar_tutoriais_ativos_primeiro()
        messages.success(request, f'Módulo "{titulo}" excluído.')
        registrar_log(
            request.user,
            LogSistema.ACTION_EXCLUSAO,
            "Tutorial",
            f"Excluiu o módulo '{titulo}'",
        )

    elif acao == "criar_categoria":
        nome = (request.POST.get("nome") or "").strip()
        icone = (request.POST.get("icone") or "bi-folder").strip()
        if not nome:
            messages.error(request, "Informe o nome da categoria.")
        elif CategoriaTutorial.objects.filter(nome__iexact=nome).exists():
            messages.error(request, "Já existe uma categoria com esse nome.")
        else:
            ordem = (CategoriaTutorial.objects.aggregate(Max("ordem"))["ordem__max"] or 0) + 1
            CategoriaTutorial.objects.create(nome=nome, slug=slugify(nome), icone=icone, ordem=ordem)
            messages.success(request, f'Categoria "{nome}" criada.')
            registrar_log(
                request.user,
                LogSistema.ACTION_CRIACAO,
                "Categoria de Tutorial",
                f"Criou a categoria '{nome}'",
            )

    elif acao == "editar_categoria":
        cat = get_object_or_404(CategoriaTutorial, pk=request.POST.get("categoria_id"))
        nome = (request.POST.get("nome") or "").strip()
        icone = (request.POST.get("icone") or "bi-folder").strip()
        if not nome:
            messages.error(request, "Informe o nome da categoria.")
        elif CategoriaTutorial.objects.exclude(pk=cat.pk).filter(nome__iexact=nome).exists():
            messages.error(request, "Já existe outra categoria com esse nome.")
        else:
            cat.nome = nome
            cat.slug = slugify(nome)
            cat.icone = icone
            cat.save()
            messages.success(request, f'Categoria "{nome}" atualizada.')
            registrar_log(
                request.user,
                LogSistema.ACTION_EDICAO,
                "Categoria de Tutorial",
                f"Editou a categoria '{nome}'",
            )

    elif acao == "excluir_categoria":
        cat = get_object_or_404(CategoriaTutorial, pk=request.POST.get("categoria_id"))
        if cat.tutoriais.exists():
            messages.error(
                request,
                f'Não é possível excluir "{cat.nome}" porque existem módulos vinculados a ela.',
            )
        else:
            nome = cat.nome
            cat.delete()
            messages.success(request, f'Categoria "{nome}" excluída.')
            registrar_log(
                request.user,
                LogSistema.ACTION_EXCLUSAO,
                "Categoria de Tutorial",
                f"Excluiu a categoria '{nome}'",
            )

    return redirect(url_destino)


ESCOPOS_RELATORIO = {
    "todos": "Servidores e eventos globais (feriados, recessos etc.)",
    "servidores": "Somente atividades dos servidores",
    "globais": "Somente eventos globais (feriados, recessos etc.)",
}


def _parse_data_iso(valor):
    try:
        return datetime.strptime(valor, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def _ids(request, campo):
    return [int(v) for v in request.GET.getlist(campo) if v.isdigit()]


@user_passes_test(e_administrador, login_url="login")
def gerar_relatorio_excel(request):
    """Gera um relatório .xlsx filtrado por período, tipo(s), servidor(es) e abrangência."""
    hoje = timezone.localdate()
    inicio = _parse_data_iso(request.GET.get("data_inicio")) or hoje.replace(day=1)
    fim = _parse_data_iso(request.GET.get("data_fim"))
    if not fim:
        prox = date(inicio.year + 1, 1, 1) if inicio.month == 12 else date(inicio.year, inicio.month + 1, 1)
        fim = prox - timedelta(days=1)

    if fim < inicio:
        messages.error(request, "A data final não pode ser anterior à data inicial.")
        return redirect("painel_admin")
    if (fim - inicio).days > 1830:
        messages.error(request, "O período máximo do relatório é de 5 anos.")
        return redirect("painel_admin")

    escopo = request.GET.get("escopo", "todos")
    if escopo not in ESCOPOS_RELATORIO:
        escopo = "todos"
    tipo_ids = _ids(request, "tipos")
    func_ids = _ids(request, "funcionarios")

    qs = (
        Atividade.objects.filter(
            Q(data_fim__isnull=True, data_inicio__range=(inicio, fim))
            | Q(data_fim__isnull=False, data_inicio__lte=fim, data_fim__gte=inicio)
        )
        .select_related("funcionario", "tipo")
        .order_by("data_inicio", "tipo__nome", "funcionario__nome")
    )

    if tipo_ids and len(set(tipo_ids)) >= TipoAtividade.objects.count():
        tipo_ids = []
    if func_ids and len(set(func_ids)) >= Funcionario.objects.count():
        func_ids = []

    if tipo_ids:
        qs = qs.filter(tipo_id__in=tipo_ids)
    if escopo == "servidores":
        qs = qs.filter(funcionario__isnull=False)
    elif escopo == "globais":
        qs = qs.filter(funcionario__isnull=True)
    if func_ids and escopo != "globais":
        filtro = Q(funcionario_id__in=func_ids)
        if escopo == "todos":
            filtro |= Q(funcionario__isnull=True)
        qs = qs.filter(filtro)

    linhas = []
    for a in qs:
        ini_ef = max(a.data_inicio, inicio)
        fim_ef = min(a.data_fim or a.data_inicio, fim)
        linhas.append({
            "ini": a.data_inicio,
            "fim": a.data_fim or a.data_inicio,
            "dias": (fim_ef - ini_ef).days + 1,
            "uteis": dias_uteis(ini_ef, fim_ef),
            "servidor": a.funcionario.nome if a.funcionario else None,
            "cargo": a.funcionario.cargo if a.funcionario else "",
            "tipo": a.tipo.nome,
            "cor": getattr(a.tipo, "cor", ""),
            "cor_texto": getattr(a.tipo, "cor_texto", ""),
            "local": a.local or "",
            "descricao": a.descricao or "",
        })

    nomes_tipos = list(TipoAtividade.objects.filter(pk__in=tipo_ids).order_by("nome").values_list("nome", flat=True))
    nomes_func = list(Funcionario.objects.filter(pk__in=func_ids).order_by("nome").values_list("nome", flat=True))
    usuario = request.user
    ctx = {
        "inicio": inicio,
        "fim": fim,
        "tipos_txt": ", ".join(nomes_tipos) if tipo_ids else "Todos",
        "servidores_txt": ", ".join(nomes_func) if func_ids else "Todos",
        "escopo_txt": ESCOPOS_RELATORIO[escopo],
        "gerado_em": timezone.localtime(),
        "gerado_por": usuario.get_full_name() or usuario.get_username(),
    }

    conteudo = gerar_xlsx(linhas, ctx)
    nome_arquivo = f"relatorio_agenda_gte_{inicio:%Y-%m-%d}_a_{fim:%Y-%m-%d}.xlsx"
    resposta = HttpResponse(
        conteudo,
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    resposta["Content-Disposition"] = f'attachment; filename="{nome_arquivo}"'
    return resposta


# ----------------------------------------------------------- funcionários ---

@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
def adicionar_funcionario(request):
    if request.method == "POST":
        nome = request.POST.get("nome", "").strip()
        cargo = request.POST.get("cargo", "").strip()
        turno = request.POST.get("turno", Funcionario.TURNO_INTEGRAL)
        atribuicoes_raw = request.POST.get("atribuicoes", "").strip()
        is_admin = request.POST.get("is_admin") == "on"

        func = Funcionario.objects.create(
            nome=nome,
            cargo=cargo,
            turno=turno,
            dia_aniversario=_int_ou_none(request.POST.get("dia_aniversario")),
            mes_aniversario=_int_ou_none(request.POST.get("mes_aniversario")),
        )

        if atribuicoes_raw:
            func.atribuicoes.set(_resolver_atribuicoes(atribuicoes_raw.split(",")))

        _sincronizar_admin(func, is_admin)

        registrar_log(
            request.user,
            LogSistema.ACTION_CRIACAO,
            "Funcionário",
            f"Cadastrou o funcionário '{func.nome}' ({func.cargo})"
        )
        return redirect(f"{reverse('painel_admin')}#funcionarios")

    return render(request, "agenda/painel/funcionario_form.html", {"titulo": "Cadastrar Funcionário"})


@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
def editar_funcionario(request, pk):
    funcionario = get_object_or_404(Funcionario, pk=pk)

    if request.method == "POST":
        funcionario.nome = request.POST.get("nome", "").strip()
        funcionario.cargo = request.POST.get("cargo", "").strip()
        funcionario.turno = request.POST.get("turno", Funcionario.TURNO_INTEGRAL)
        funcionario.dia_aniversario = _int_ou_none(request.POST.get("dia_aniversario"))
        funcionario.mes_aniversario = _int_ou_none(request.POST.get("mes_aniversario"))
        funcionario.ativo = request.POST.get("ativo") == "on"

        is_admin = request.POST.get("is_admin") == "on"
        funcionario.save()
        _sincronizar_admin(funcionario, is_admin)

        registrar_log(
            request.user,
            LogSistema.ACTION_EDICAO,
            "Funcionário",
            f"Editou o cadastro do funcionário '{funcionario.nome}' (Admin: {is_admin})"
        )
        return redirect(f"{reverse('painel_admin')}#funcionarios")

    return render(request, "agenda/painel/funcionario_form.html", {"funcionario": funcionario, "titulo": "Editar Funcionário"})


@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
def excluir_funcionario(request, pk):
    funcionario = get_object_or_404(Funcionario, pk=pk)
    if request.method == "POST":
        nome = funcionario.nome
        funcionario.delete()
        registrar_log(
            request.user,
            LogSistema.ACTION_EXCLUSAO,
            "Funcionário",
            f"Excluiu o funcionário '{nome}' do sistema"
        )
        messages.success(request, f"Funcionário '{nome}' excluído com sucesso!")
        return redirect(f"{reverse('painel_admin')}#funcionarios")

    return render(request, "agenda/painel/funcionario_confirmar_exclusao.html", {"funcionario": funcionario})


@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
def adicionar_tipo_atividade(request):
    if request.method == "POST":
        form = TipoAtividadeForm(request.POST)
        if form.is_valid():
            tipo = form.save()
            registrar_log(request.user, LogSistema.ACTION_CRIACAO, "Tipo de Atividade", f"Criou o tipo '{tipo.nome}'")
            messages.success(request, "Tipo de atividade adicionado com sucesso!")
            return redirect(f"{reverse('painel_admin')}#tipos")
    else:
        form = TipoAtividadeForm()
    
    context = {
        "form": form,
        "titulo": "Novo Tipo de Atividade"
    }
    return render(request, "agenda/painel/form_tipo_atividade.html", context)


@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
def editar_tipo_atividade(request, pk):
    tipo = get_object_or_404(TipoAtividade, pk=pk)
    
    if request.method == "POST":
        form = TipoAtividadeForm(request.POST, instance=tipo)
        if form.is_valid():
            form.save()
            registrar_log(request.user, LogSistema.ACTION_EDICAO, "Tipo de Atividade", f"Atualizou o tipo '{tipo.nome}'")
            messages.success(request, "Tipo de atividade atualizado com sucesso!")
            return redirect(f"{reverse('painel_admin')}#tipos")
    else:
        form = TipoAtividadeForm(instance=tipo)
        
    context = {
        "form": form,
        "titulo": "Editar Tipo de Atividade"
    }
    return render(request, "agenda/painel/form_tipo_atividade.html", context)


@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
def excluir_tipo_atividade(request, pk):
    tipo = get_object_or_404(TipoAtividade, pk=pk)
    
    if request.method == "POST":
        nome = tipo.nome
        tipo.delete()
        registrar_log(request.user, LogSistema.ACTION_EXCLUSAO, "Tipo de Atividade", f"Excluiu o tipo '{nome}'")
        messages.success(request, "Tipo de atividade excluído com sucesso!")
        return redirect(f"{reverse('painel_admin')}#tipos")
        
    return render(request, "agenda/painel/confirmar_exclusao.html", {"item": tipo.nome})


# --------------------------------------------------------------- calendário ---

@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
def importar_calendario_texto(request):
    if request.method != "POST":
        return redirect("painel_admin")

    destino = f"{reverse('painel_admin')}#calendario"
    ano = request.POST.get("ano")
    texto_calendario = request.POST.get("texto_calendario", "").strip()

    if not ano or not texto_calendario:
        messages.error(request, "Preencha o ano e cole o texto gerado pela IA.")
        return redirect(destino)

    try:
        ano_letivo = int(ano)
    except ValueError:
        messages.error(request, "O ano fornecido é inválido.")
        return redirect(destino)

    tipo_feriado = TipoAtividade.objects.get_or_create(nome="Feriado")[0]
    tipo_recesso = TipoAtividade.objects.get_or_create(nome="Férias/Recesso")[0]
    tipo_evento = TipoAtividade.objects.get_or_create(nome="Evento Escolar")[0]
    tipos = {
        "feriado": tipo_feriado,
        "recesso": tipo_recesso,
        "férias/recesso": tipo_recesso,
        "ferias/recesso": tipo_recesso,
        "evento escolar": tipo_evento,
    }

    # 1) Interpreta tudo em memória ANTES de tocar no banco.
    #    (Antes: o DELETE do ano rodava primeiro; texto inválido apagava o
    #    calendário existente e ainda fazia commit.)
    parseados = []
    for linha in texto_calendario.splitlines():
        partes = [p.strip() for p in linha.split("|")]
        if len(partes) == 3:
            dt_ini_str, tipo_str, descricao = partes
            dt_fim_str = None
        elif len(partes) == 4:
            dt_ini_str, dt_fim_str, tipo_str, descricao = partes
        else:
            continue

        try:
            data_inicio = datetime.strptime(dt_ini_str, "%Y-%m-%d").date()
            data_fim = datetime.strptime(dt_fim_str, "%Y-%m-%d").date() if dt_fim_str else None
        except ValueError as exc:
            logger.warning("Linha do calendário ignorada '%s': %s", linha, exc)
            continue

        if data_fim and data_fim < data_inicio:  # bulk_create não roda clean()
            logger.warning("Linha do calendário ignorada (fim < início): '%s'", linha)
            continue

        parseados.append((data_inicio, data_fim, tipos.get(tipo_str.lower(), tipo_feriado), descricao))

    if not parseados:
        messages.warning(request, "Nenhum evento válido foi reconhecido no texto fornecido.")
        return redirect(destino)

    # 2) Só agora substitui o ano.
    Atividade.objects.filter(
        funcionario__isnull=True,
        data_inicio__year=ano_letivo,
        tipo__nome__in=["Feriado", "Férias/Recesso", "Evento Escolar"],
    ).delete()

    # 3) Dedupe só contra o intervalo de datas importado (antes: tabela inteira).
    datas = [p[0] for p in parseados]
    existentes = set(
        Atividade.objects.filter(
            funcionario__isnull=True,
            tipo_id__in=list({t.pk for t in tipos.values()}),
            data_inicio__range=(min(datas), max(datas)),
        ).values_list("data_inicio", "tipo_id", "descricao")
    )

    novos = []
    for data_inicio, data_fim, tipo_obj, descricao in parseados:
        chave = (data_inicio, tipo_obj.pk, descricao)
        if chave in existentes:
            continue
        existentes.add(chave)
        novos.append(Atividade(
            funcionario=None,
            data_inicio=data_inicio,
            data_fim=data_fim,
            tipo=tipo_obj,
            descricao=descricao,
        ))

    Atividade.objects.bulk_create(novos)
    contador_criados = len(novos)

    registrar_log(
        request.user,
        LogSistema.ACTION_CRIACAO,
        "Calendário Escolar",
        f"Importou via texto o calendário de {ano} ({contador_criados} registos gerados)"
    )

    if contador_criados == 0:
        messages.warning(request, "Nenhum evento válido foi reconhecido no texto fornecido.")
    else:
        messages.success(request, f"Calendário importado com sucesso! {contador_criados} eventos gerados na agenda.")

    return redirect(destino)
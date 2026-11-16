import logging
import unicodedata
from io import StringIO
from datetime import date, datetime, timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.management import call_command
from django.db import transaction
from django.db.models import Q, Case, When, Value, IntegerField, Count, Prefetch
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.urls import reverse

from agenda.assessoramento import garantir_opcoes_padrao
from agenda.forms import TipoAtividadeForm
from agenda.models import Atividade, TipoAtividade, LogSistema, OpcaoAssessoramento, RespostaAssessoramento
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


@login_required(login_url="login")
def atribuicoes_equipe(request):
    """
    Mapa de atribuições (Por pessoa / Por atribuição + Busca Unificada).
    """
    membros_ativos = (
        Funcionario.objects.filter(ativo=True)
        .exclude(cargo__icontains="Tecsystem")
        .exclude(nome__iexact="GTE")
        .order_by("nome")
    )

    funcionarios = list(
        membros_ativos.prefetch_related(
            Prefetch("atribuicoes", queryset=Atribuicao.objects.order_by("nome"))
        )
    )
    atribuicoes = list(
        Atribuicao.objects.order_by("nome").prefetch_related(
            Prefetch("funcionarios", queryset=membros_ativos, to_attr="responsaveis")
        )
    )

    pessoas = []
    for f in funcionarios:
        nomes = [a.nome for a in f.atribuicoes.all()]
        cargo = f.cargo or "Membro GTE"
        pessoas.append({
            "pk": f.pk,
            "nome": f.nome,
            "cargo": cargo,
            "turno": f.turno,
            "turno_label": f.get_turno_display(),
            "iniciais": _iniciais_mapa(f.nome),
            "atribuicoes": nomes,
            "qtd": len(nomes),
            "search_perfil": _normalizar_busca(f.nome, cargo, f.get_turno_display()),
            "search": _normalizar_busca(f.nome, cargo, f.get_turno_display(), *nomes),
        })

    cards_atribuicao = []
    for a in atribuicoes:
        responsaveis = [{
            "nome": r.nome,
            "turno": r.turno,
            "turno_label": r.get_turno_display(),
            "iniciais": _iniciais_mapa(r.nome),
        } for r in a.responsaveis]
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
        atribuicoes_raw = request.POST.get("atribuicoes", "").split(",")
        cargo = request.POST.get("cargo", "").strip()

        funcionario.cargo = cargo
        
        novas_atribuicoes = []
        for tag in atribuicoes_raw:
            tag_limpa = tag.strip()
            if tag_limpa:
                obj, _ = Atribuicao.objects.get_or_create(nome=tag_limpa)
                if obj not in novas_atribuicoes:
                    novas_atribuicoes.append(obj)
        
        funcionario.atribuicoes.set(novas_atribuicoes)
        funcionario.save()

        registrar_log(
            request.user,
            LogSistema.ACTION_EDICAO,
            "Atribuições de Funcionário",
            f"Atualizou as atribuições/cargo de {funcionario.nome}"
        )
        # Volta para o mapa já com a pessoa editada selecionada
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
    if request.method == "POST":
        acao = request.POST.get("acao")
        
        if acao == "criar":
            nome = request.POST.get("nome", "").strip()
            if nome:
                atrib, criada = Atribuicao.objects.get_or_create(nome=nome)
                if criada:
                    registrar_log(request.user, LogSistema.ACTION_CRIACAO, "Atribuição Global", f"Criou a atribuição '{nome}'")
                    messages.success(request, f"Atribuição '{nome}' criada com sucesso!")
                
        elif acao == "editar":
            atribuicao_id = request.POST.get("atribuicao_id")
            novo_nome = request.POST.get("novo_nome", "").strip()
            if atribuicao_id and novo_nome:
                atrib = get_object_or_404(Atribuicao, pk=atribuicao_id)
                nome_antigo = atrib.nome
                atrib.nome = novo_nome
                atrib.save()
                registrar_log(request.user, LogSistema.ACTION_EDICAO, "Atribuição Global", f"Renomeou atribuição '{nome_antigo}' para '{novo_nome}'")
                messages.success(request, f"Atribuição '{nome_antigo}' renomeada para '{novo_nome}' em todos os funcionários!")

        elif acao == "vincular_funcionarios":
            atribuicao_id = request.POST.get("atribuicao_id")
            if atribuicao_id:
                atrib = get_object_or_404(Atribuicao, pk=atribuicao_id)
                func_ids = [int(fid) for fid in request.POST.getlist("funcionarios") if fid.isdigit()]
                selecionados = list(Funcionario.objects.filter(pk__in=func_ids))
                atrib.funcionarios.set(selecionados)
                registrar_log(
                    request.user,
                    LogSistema.ACTION_EDICAO,
                    "Atribuição Global",
                    f"Atualizou os servidores vinculados à atribuição '{atrib.nome}' ({len(selecionados)} servidor(es))"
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

    return redirect("painel_admin")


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

    todas_atribuicoes = list(
        Atribuicao.objects.annotate(qtd_funcionarios=Count("funcionarios"))
        .prefetch_related("funcionarios")
        .order_by("nome")
    )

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
        "pagina_atual": "painel_admin",
    }
    return render(request, "agenda/painel/painel_admin.html", contexto)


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


@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
def adicionar_funcionario(request):
    if request.method == "POST":
        nome = request.POST.get("nome", "").strip()
        cargo = request.POST.get("cargo", "").strip()
        turno = request.POST.get("turno", Funcionario.TURNO_INTEGRAL)
        atribuicoes_raw = request.POST.get("atribuicoes", "").strip()
        dia_aniv = request.POST.get("dia_aniversario")
        mes_aniv = request.POST.get("mes_aniversario")
        is_admin = request.POST.get("is_admin") == "on"

        func = Funcionario.objects.create(
            nome=nome,
            cargo=cargo,
            turno=turno,
            dia_aniversario=int(dia_aniv) if dia_aniv else None,
            mes_aniversario=int(mes_aniv) if mes_aniv else None,
        )

        if atribuicoes_raw:
            tags = [t.strip() for t in atribuicoes_raw.split(",") if t.strip()]
            objs = [Atribuicao.objects.get_or_create(nome=t)[0] for t in tags]
            func.atribuicoes.set(objs)

        user_obj = getattr(func, "user", None)
        if user_obj:
            user_obj.is_staff = is_admin
            user_obj.is_superuser = is_admin
            user_obj.save()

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

        dia_aniv = request.POST.get("dia_aniversario")
        mes_aniv = request.POST.get("mes_aniversario")
        funcionario.dia_aniversario = int(dia_aniv) if dia_aniv else None
        funcionario.mes_aniversario = int(mes_aniv) if mes_aniv else None
        funcionario.ativo = request.POST.get("ativo") == "on"

        is_admin = request.POST.get("is_admin") == "on"
        funcionario.save()

        user_obj = getattr(funcionario, "user", None)
        if user_obj:
            user_obj.is_staff = is_admin
            user_obj.is_superuser = is_admin
            user_obj.save()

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


@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
def importar_calendario_texto(request):
    if request.method == "POST":
        ano = request.POST.get("ano")
        texto_calendario = request.POST.get("texto_calendario", "").strip()
        
        if not ano or not texto_calendario:
            messages.error(request, "Preencha o ano e cole o texto gerado pela IA.")
            return redirect(f"{reverse('painel_admin')}#calendario")
            
        try:
            ano_letivo = int(ano)
        except ValueError:
            messages.error(request, "O ano fornecido é inválido.")
            return redirect(f"{reverse('painel_admin')}#calendario")

        Atividade.objects.filter(
            funcionario__isnull=True,
            data_inicio__year=ano_letivo,
            tipo__nome__in=["Feriado", "Férias/Recesso", "Evento Escolar"],
        ).delete()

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

        existentes = set(
            Atividade.objects.filter(
                funcionario__isnull=True,
                tipo_id__in={t.pk for t in tipos.values()},
            ).values_list("data_inicio", "tipo_id", "descricao")
        )

        novos = []
        linhas = texto_calendario.split("\n")

        for linha in linhas:
            linha = linha.strip()
            if not linha or "|" not in linha:
                continue
                
            partes = [p.strip() for p in linha.split("|")]
            
            try:
                if len(partes) == 3:
                    dt_ini_str, tipo_str, descricao = partes
                    dt_fim_str = None
                elif len(partes) == 4:
                    dt_ini_str, dt_fim_str, tipo_str, descricao = partes
                else:
                    continue

                data_inicio = datetime.strptime(dt_ini_str, "%Y-%m-%d").date()
                data_fim = datetime.strptime(dt_fim_str, "%Y-%m-%d").date() if dt_fim_str else None
                
                tipo_obj = tipos.get(tipo_str.lower(), tipo_feriado)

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
            except Exception as exc:
                logger.error("Erro ao processar linha do calendário '%s': %s", linha, exc)
                continue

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
            
        return redirect(f"{reverse('painel_admin')}#calendario")
            
    return redirect("painel_admin")
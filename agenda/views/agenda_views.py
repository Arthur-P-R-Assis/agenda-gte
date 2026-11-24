import csv
from datetime import date, timedelta
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Case, When, Value, IntegerField, Max
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.utils import timezone

from agenda.models import Atividade, LogSistema, ObservacaoGeral, ReservaSala, TipoAtividade
from agenda.utils import limites_mes, parse_mes
from funcionarios.models import Funcionario


def e_evento_especial(tipo):
    """True quando o tipo é um afastamento (abono, férias, TRE, atestado...).

    Aceita um TipoAtividade. A classificação é definida pelo administrador
    no cadastro do tipo (campo `categoria`), e não mais pelo nome.
    """
    return tipo.e_afastamento


def _anotar_ordem_exibicao(queryset):
    """Ordena: eventos globais -> atividades -> afastamentos."""
    return queryset.annotate(
        ordem_exibicao=Case(
            When(funcionario__isnull=True, then=Value(1)),
            When(tipo__categoria=TipoAtividade.CATEGORIA_AFASTAMENTO, then=Value(3)),
            default=Value(2),
            output_field=IntegerField(),
        )
    ).order_by("ordem_exibicao", "tipo__nome", "funcionario__nome")


# Quantidade máxima de lembretes exibidos no dashboard.
LIMITE_LEMBRETES = 5

# Janela (em dias) usada no dashboard para "próximas atividades" e lembretes.
# Evita carregar todas as atividades futuras do banco a cada acesso.
JANELA_PROXIMAS_DIAS = 90


@login_required(login_url="login")
def agenda_dia(request):
    data_str = request.GET.get("data")
    if data_str:
        try:
            data = date.fromisoformat(data_str)
        except ValueError:
            data = timezone.localdate()
    else:
        data = timezone.localdate()

    atividades_todas = _anotar_ordem_exibicao(
        Atividade.objects.filter(
            Q(data_inicio=data, data_fim__isnull=True) |
            Q(data_inicio__lte=data, data_fim__gte=data)
        )
        .select_related("funcionario", "tipo")
    )

    atividades = []
    eventos_especiais = []

    for a in atividades_todas:
        if e_evento_especial(a.tipo):
            eventos_especiais.append(a)
        else:
            atividades.append(a)

    observacao = ObservacaoGeral.objects.filter(data=data).first()
    aniversariantes = Funcionario.objects.filter(
        ativo=True,
        dia_aniversario=data.day,
        mes_aniversario=data.month
    )

    contexto = {
        "data": data,
        "atividades": atividades,
        "eventos_especiais": eventos_especiais,
        "observacao": observacao,
        "aniversariantes": aniversariantes,
        "dia_anterior": data - timedelta(days=1),
        "dia_seguinte": data + timedelta(days=1),
        "pagina_atual": "agenda",
    }
    return render(request, "agenda/agenda_dia.html", contexto)


@login_required(login_url="login")
def calendario_mes(request):
    hoje = timezone.localdate()
    data_mes = parse_mes(request.GET.get("mes"), hoje)
    primeiro_dia, ultimo_dia = limites_mes(data_mes)

    atividades = _anotar_ordem_exibicao(
        Atividade.objects.filter(
            Q(data_inicio__range=(primeiro_dia, ultimo_dia), data_fim__isnull=True) |
            Q(data_inicio__lte=ultimo_dia, data_fim__gte=primeiro_dia)
        )
        .select_related("funcionario", "tipo")
    )

    aniversariantes_mes = Funcionario.objects.filter(
        ativo=True,
        mes_aniversario=data_mes.month
    )

    aniversariantes_por_dia = {}
    for f in aniversariantes_mes:
        if f.dia_aniversario:
            aniversariantes_por_dia.setdefault(f.dia_aniversario, []).append(f)

    # Observações do mês (uma por dia): exibidas no topo de cada célula do calendário
    observacoes_por_dia = {
        o.data: o
        for o in ObservacaoGeral.objects.filter(data__range=(primeiro_dia, ultimo_dia))
    }

    atividades_por_dia = {}
    for atividade in atividades:
        inicio = max(atividade.data_inicio, primeiro_dia)
        fim = min(atividade.data_fim or atividade.data_inicio, ultimo_dia)
        dia = inicio
        while dia <= fim:
            atividades_por_dia.setdefault(dia, []).append(atividade)
            dia += timedelta(days=1)

    for dia in atividades_por_dia:
        atividades_por_dia[dia].sort(
            key=lambda a: (
                a.ordem_exibicao,
                a.tipo.nome,
                a.funcionario.nome if a.funcionario else ''
            )
        )

    primeiro_dia_semana = (primeiro_dia.weekday() + 1) % 7
    dias = []

    for numero in range(1, ultimo_dia.day + 1):
        data_atual = date(data_mes.year, data_mes.month, numero)
        dias.append({
            "numero": numero,
            "data": data_atual,
            "observacao": observacoes_por_dia.get(data_atual),
            "atividades": atividades_por_dia.get(data_atual, []),
            "aniversariantes": aniversariantes_por_dia.get(numero, []),
        })

    espacos_inicio = [None] * primeiro_dia_semana
    total_celulas = len(espacos_inicio) + len(dias)
    espacos_fim = (7 - (total_celulas % 7)) % 7

    calendario = espacos_inicio + dias + [None] * espacos_fim
    semanas = [calendario[i:i + 7] for i in range(0, len(calendario), 7)]

    contexto = {
        "data_mes": data_mes,
        "semanas": semanas,
        "mes_anterior": (primeiro_dia - timedelta(days=1)).replace(day=1),
        "mes_seguinte": ultimo_dia + timedelta(days=1),
        "pagina_atual": "calendario",
        "hoje": hoje,
    }
    return render(request, "agenda/calendario_mes.html", contexto)


@login_required(login_url="login")
def dashboard(request):
    hoje = timezone.localdate()
    hora_atual = timezone.localtime().hour

    atividades_hoje_todas = list(
        Atividade.objects.filter(
            Q(data_inicio=hoje, data_fim__isnull=True) |
            Q(data_inicio__lte=hoje, data_fim__gte=hoje)
        )
        .select_related("funcionario", "tipo")
        .order_by("funcionario__nome")
    )

    atividades_hoje_lista = [
        a for a in atividades_hoje_todas
        if not e_evento_especial(a.tipo)
    ]

    atividades_hoje_count = sum(
        1 for a in atividades_hoje_todas
        if a.funcionario_id is not None and not e_evento_especial(a.tipo)
    )

    # Agrupa uma vez por funcionário: evita varrer a lista inteira a cada iteração.
    atividades_por_funcionario = {}
    for a in atividades_hoje_todas:
        atividades_por_funcionario.setdefault(a.funcionario_id, []).append(a)

    # Próximas atividades futuras (apenas tarefas atreladas a um funcionário específico).
    # A separação tarefa/afastamento é feita no banco: só o necessário é trazido.
    proximas_base = Atividade.objects.filter(
        data_inicio__gt=hoje,
        data_inicio__lte=hoje + timedelta(days=JANELA_PROXIMAS_DIAS),
        funcionario__isnull=False
    )

    proximas_trabalho = proximas_base.exclude(
        tipo__categoria=TipoAtividade.CATEGORIA_AFASTAMENTO
    )
    proximas_atividades_count = proximas_trabalho.count()
    proximas_atividades_exibicao = list(
        proximas_trabalho
        .select_related("funcionario", "tipo")
        .order_by("data_inicio", "funcionario__nome")[:5]
    )

    lembretes = list(
        proximas_base.filter(tipo__categoria=TipoAtividade.CATEGORIA_AFASTAMENTO)
        .select_related("funcionario", "tipo")
        .order_by("data_inicio", "funcionario__nome")[:LIMITE_LEMBRETES]
    )

    observacao = ObservacaoGeral.objects.filter(data=hoje).first()

    # Exclui Tecsystem e o registro genérico 'GTE' da listagem de situação da equipe
    funcionarios_gte = Funcionario.objects.filter(ativo=True).exclude(
        cargo__icontains="Tecsystem"
    ).exclude(
        nome__iexact="GTE"
    ).order_by("nome")

    situacao_funcionarios = []

    for funcionario in funcionarios_gte:
        atividades_func = atividades_por_funcionario.get(funcionario.id, [])

        ausencia = next(
            (a for a in atividades_func if e_evento_especial(a.tipo)),
            None
        )

        # Só conta como "ocupado" quem tem ao menos uma atividade de trabalho
        # (afastamentos nunca entram, mesmo havendo mais de um no dia).
        atividade_trabalho = next(
            (a for a in atividades_func if not e_evento_especial(a.tipo)),
            None
        )

        if ausencia:
            situacao = "ausencia"
            texto_situacao = ausencia.tipo.nome
        elif funcionario.turno == Funcionario.TURNO_MATUTINO and hora_atual >= 12:
            situacao = "fora"
            texto_situacao = "Fora do expediente"
        elif funcionario.turno == Funcionario.TURNO_VESPERTINO and (hora_atual < 12 or hora_atual >= 18):
            situacao = "fora"
            texto_situacao = "Fora do expediente"
        elif hasattr(Funcionario, "TURNO_INTEGRAL") and funcionario.turno == Funcionario.TURNO_INTEGRAL and hora_atual >= 18:
            situacao = "fora"
            texto_situacao = "Fora do expediente"
        elif atividade_trabalho:
            situacao = "ocupado"
            texto_situacao = "Ocupado"
        else:
            situacao = "livre"
            texto_situacao = "Livre"

        situacao_funcionarios.append({
            "funcionario": funcionario,
            "situacao": situacao,
            "texto_situacao": texto_situacao,
            "tipo_ausencia": ausencia.tipo if ausencia else None,
            "ocupado": bool(atividade_trabalho),
            "atividades": atividades_func,
        })

    ordem_prioridade = {"livre": 0, "ocupado": 1, "ausencia": 2, "fora": 3}
    situacao_funcionarios.sort(
        key=lambda item: (ordem_prioridade.get(item["situacao"], 4), item["funcionario"].nome)
    )

    contexto = {
        "hoje": hoje,
        "atividades_hoje": atividades_hoje_lista,
        "atividades_hoje_count": atividades_hoje_count,
        "proximas_atividades": proximas_atividades_exibicao,
        "proximas_atividades_count": proximas_atividades_count,
        "lembretes": lembretes,
        "observacao": observacao,
        "situacao_funcionarios": situacao_funcionarios,
        "total_funcionarios": len(situacao_funcionarios),
        "pagina_atual": "dashboard",
    }

    return render(request, "agenda/dashboard.html", contexto)


@login_required(login_url="login")
def gerar_relatorio_mes(request):
    hoje = timezone.localdate()
    data_mes = parse_mes(request.GET.get("mes"), hoje)
    primeiro_dia, ultimo_dia = limites_mes(data_mes)

    atividades = (
        Atividade.objects.filter(
            funcionario__isnull=False,
            data_inicio__lte=ultimo_dia
        )
        .filter(
            Q(data_fim__isnull=True, data_inicio__gte=primeiro_dia) |
            Q(data_fim__gte=primeiro_dia)
        )
        .exclude(tipo__categoria=TipoAtividade.CATEGORIA_AFASTAMENTO)
        .select_related("funcionario", "tipo")
        .only(
            "data_inicio", "data_fim", "local", "descricao",
            "funcionario__nome", "tipo__nome",
        )
        .order_by("data_inicio", "funcionario__nome")
    )

    nome_arquivo = f"relatorio_atividades_{data_mes.strftime('%Y_%m')}.csv"
    response = HttpResponse(content_type="text/csv; charset=utf-8-sig")
    response["Content-Disposition"] = f'attachment; filename="{nome_arquivo}"'

    writer = csv.writer(response, delimiter=";")
    writer.writerow(["Data Início", "Data Fim", "Funcionário", "Tipo de Atividade", "Local / Escola", "Descrição"])

    for a in atividades:
        writer.writerow([
            a.data_inicio.strftime("%d/%m/%Y"),
            a.data_fim.strftime("%d/%m/%Y") if a.data_fim else a.data_inicio.strftime("%d/%m/%Y"),
            a.funcionario.nome if a.funcionario else "",
            a.tipo.nome,
            a.local or "",
            a.descricao or ""
        ])

    return response


@login_required(login_url="login")
def versao_agenda(request):
    """Retorna uma assinatura leve do estado atual dos dados da agenda."""
    ultimo_log = LogSistema.objects.aggregate(Max("id"))["id__max"] or 0
    ultima_atividade = Atividade.objects.aggregate(Max("id"))["id__max"] or 0
    total_atividades = Atividade.objects.count()
    ultima_obs = ObservacaoGeral.objects.aggregate(Max("atualizado_em"))["atualizado_em__max"]
    ultima_reserva = ReservaSala.objects.aggregate(Max("id"))["id__max"] or 0
    total_reservas = ReservaSala.objects.count()

    assinatura = f"{ultimo_log}-{ultima_atividade}-{total_atividades}-{ultima_obs}-{ultima_reserva}-{total_reservas}"
    return JsonResponse({"versao": assinatura})
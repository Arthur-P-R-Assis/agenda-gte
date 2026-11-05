import csv
from datetime import date, timedelta
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Case, When, Value, IntegerField
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone

from agenda.models import Atividade, ObservacaoGeral
from funcionarios.models import Funcionario

# Função auxiliar para identificar tipos de afastamentos/lembretes
def e_evento_especial(nome_tipo):
    nome = nome_tipo.lower()
    return any(k in nome for k in ["abono", "férias", "ferias", "tre"])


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

    atividades_todas = (
        Atividade.objects.filter(
            Q(data_inicio=data, data_fim__isnull=True) |
            Q(data_inicio__lte=data, data_fim__gte=data)
        )
        .select_related("funcionario", "tipo")
        .annotate(
            ordem_exibicao=Case(
                When(funcionario__isnull=True, then=Value(1)),
                When(tipo__nome__icontains='Abono', then=Value(3)),
                When(tipo__nome__icontains='Férias', then=Value(4)),
                When(tipo__nome__icontains='Ferias', then=Value(4)),
                When(tipo__nome__icontains='TRE', then=Value(5)),
                default=Value(2),
                output_field=IntegerField(),
            )
        )
        .order_by("ordem_exibicao", "tipo__nome", "funcionario__nome")
    )

    atividades = []
    eventos_especiais = []
    
    for a in atividades_todas:
        if e_evento_especial(a.tipo.nome):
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
    mes_str = request.GET.get("mes")

    if mes_str:
        try:
            ano, mes = map(int, mes_str.split("-"))
            data_mes = date(ano, mes, 1)
        except (ValueError, TypeError):
            data_mes = hoje.replace(day=1)
    else:
        data_mes = hoje.replace(day=1)

    primeiro_dia = data_mes
    proximo_mes = date(data_mes.year + 1, 1, 1) if data_mes.month == 12 else date(data_mes.year, data_mes.month + 1, 1)
    ultimo_dia = proximo_mes - timedelta(days=1)

    atividades = (
        Atividade.objects.filter(
            Q(data_inicio__range=(primeiro_dia, ultimo_dia), data_fim__isnull=True) |
            Q(data_inicio__lte=ultimo_dia, data_fim__gte=primeiro_dia)
        )
        .select_related("funcionario", "tipo")
        .annotate(
            ordem_exibicao=Case(
                When(funcionario__isnull=True, then=Value(1)),
                When(tipo__nome__icontains='Abono', then=Value(3)),
                When(tipo__nome__icontains='Férias', then=Value(4)),
                When(tipo__nome__icontains='Ferias', then=Value(4)),
                When(tipo__nome__icontains='TRE', then=Value(5)),
                default=Value(2),
                output_field=IntegerField(),
            )
        )
        .order_by("ordem_exibicao", "tipo__nome", "funcionario__nome")
    )

    aniversariantes_mes = Funcionario.objects.filter(
        ativo=True,
        mes_aniversario=data_mes.month
    )

    aniversariantes_por_dia = {}
    for f in aniversariantes_mes:
        if f.dia_aniversario:
            aniversariantes_por_dia.setdefault(f.dia_aniversario, []).append(f)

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
        "mes_anterior": date(data_mes.year - 1, 12, 1) if data_mes.month == 1 else date(data_mes.year, data_mes.month - 1, 1),
        "mes_seguinte": date(data_mes.year + 1, 1, 1) if data_mes.month == 12 else date(data_mes.year, data_mes.month + 1, 1),
        "pagina_atual": "calendario",
        "hoje": hoje,
    }
    return render(request, "agenda/calendario_mes.html", contexto)


@login_required(login_url="login")
def dashboard(request):
    hoje = timezone.localdate()
    hora_atual = timezone.localtime().hour

    atividades_hoje_todas = (
        Atividade.objects.filter(
            Q(data_inicio=hoje, data_fim__isnull=True) |
            Q(data_inicio__lte=hoje, data_fim__gte=hoje)
        )
        .select_related("funcionario", "tipo")
        .order_by("funcionario__nome")
    )

    atividades_hoje_lista = [
        a for a in atividades_hoje_todas
        if not e_evento_especial(a.tipo.nome)
    ]

    atividades_hoje_count = sum(
        1 for a in atividades_hoje_todas
        if a.funcionario_id is not None and not e_evento_especial(a.tipo.nome)
    )

    # Próximas atividades futuras (apenas tarefas atreladas a um funcionário específico)
    proximas_todas = (
        Atividade.objects.filter(
            data_inicio__gt=hoje,
            data_inicio__lte=hoje + timedelta(days=JANELA_PROXIMAS_DIAS),
            funcionario__isnull=False
        )
        .select_related("funcionario", "tipo")
        .order_by("data_inicio", "funcionario__nome")
    )

    proximas_atividades_lista = []
    lembretes = []

    for a in proximas_todas:
        if e_evento_especial(a.tipo.nome):
            lembretes.append(a)
        else:
            proximas_atividades_lista.append(a)

    proximas_atividades_count = len(proximas_atividades_lista)
    proximas_atividades_exibicao = proximas_atividades_lista[:5]

    observacao = ObservacaoGeral.objects.filter(data=hoje).first()

    # Exclui Tecsystem e o registro genérico 'GTE' da listagem de situação da equipe
    funcionarios_gte = Funcionario.objects.filter(ativo=True).exclude(
        cargo__icontains="Tecsystem"
    ).exclude(
        nome__iexact="GTE"
    ).order_by("nome")

    situacao_funcionarios = []

    for funcionario in funcionarios_gte:
        atividades_func = [a for a in atividades_hoje_todas if a.funcionario_id == funcionario.id]

        ausencia = next(
            (a for a in atividades_func if e_evento_especial(a.tipo.nome)),
            None
        )

        atividade_trabalho = next(
            (a for a in atividades_func if a != ausencia),
            None
        )

        if ausencia:
            situacao = "ausencia"
            texto_situacao = ausencia.tipo.nome
        elif funcionario.turno == Funcionario.TURNO_MATUTINO and hora_atual >= 12:
            situacao = "fora"
            texto_situacao = "Fora do expediente"
        elif funcionario.turno == Funcionario.TURNO_VESPERTINO and hora_atual < 12:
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
        "lembretes": lembretes[:10],
        "observacao": observacao,
        "situacao_funcionarios": situacao_funcionarios,
        "total_funcionarios": len(situacao_funcionarios),
        "pagina_atual": "dashboard",
    }

    return render(request, "agenda/dashboard.html", contexto)


@login_required(login_url="login")
def gerar_relatorio_mes(request):
    mes_str = request.GET.get("mes")
    hoje = timezone.localdate()

    if mes_str:
        try:
            ano, mes = map(int, mes_str.split("-"))
            data_mes = date(ano, mes, 1)
        except (ValueError, TypeError):
            data_mes = hoje.replace(day=1)
    else:
        data_mes = hoje.replace(day=1)

    primeiro_dia = data_mes
    proximo_mes = date(data_mes.year + 1, 1, 1) if data_mes.month == 12 else date(data_mes.year, data_mes.month + 1, 1)
    ultimo_dia = proximo_mes - timedelta(days=1)

    atividades = (
        Atividade.objects.filter(
            funcionario__isnull=False,
            data_inicio__lte=ultimo_dia
        )
        .filter(
            Q(data_fim__isnull=True, data_inicio__gte=primeiro_dia) |
            Q(data_fim__gte=primeiro_dia)
        )
        .exclude(tipo__nome__icontains="Abono")
        .exclude(tipo__nome__icontains="Férias")
        .exclude(tipo__nome__icontains="Ferias")
        .exclude(tipo__nome__icontains="TRE")
        .select_related("funcionario", "tipo")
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
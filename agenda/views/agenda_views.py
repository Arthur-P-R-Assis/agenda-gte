from datetime import date, timedelta
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Case, When, Value, IntegerField
from django.shortcuts import render
from django.utils import timezone

from agenda.models import Atividade, ObservacaoGeral
from funcionarios.models import Funcionario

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
                When(tipo__nome__icontains='Férias', then=Value(3)),
                When(tipo__nome__icontains='Abono', then=Value(2)),
                default=Value(1),
                output_field=IntegerField(),
            )
        )
        .order_by("ordem_exibicao", "tipo__nome", "funcionario__nome")
    )

    atividades = [
        a for a in atividades_todas
        if not ("abono" in a.tipo.nome.lower() or "férias" in a.tipo.nome.lower() or "ferias" in a.tipo.nome.lower())
    ]

    observacao = ObservacaoGeral.objects.filter(data=data).first()
    aniversariantes = Funcionario.objects.filter(
        ativo=True,
        dia_aniversario=data.day,
        mes_aniversario=data.month
    )

    contexto = {
        "data": data,
        "atividades": atividades,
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
                When(tipo__nome__icontains='Férias', then=Value(3)),
                When(tipo__nome__icontains='Abono', then=Value(2)),
                default=Value(1),
                output_field=IntegerField(),
            )
        )
        .order_by("data_inicio", "ordem_exibicao", "tipo__nome", "funcionario__nome")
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

    atividades_hoje = [
        a for a in atividades_hoje_todas
        if not ("abono" in a.tipo.nome.lower() or "férias" in a.tipo.nome.lower() or "ferias" in a.tipo.nome.lower())
    ]

    proximas_todas = (
        Atividade.objects.filter(data_inicio__gt=hoje)
        .select_related("funcionario", "tipo")
        .order_by("data_inicio", "funcionario__nome")
    )

    proximas_atividades = []
    lembretes = []

    for a in proximas_todas:
        nome_tipo = a.tipo.nome.lower()
        if "abono" in nome_tipo or "férias" in nome_tipo or "ferias" in nome_tipo:
            lembretes.append(a)
        else:
            proximas_atividades.append(a)

    observacao = ObservacaoGeral.objects.filter(data=hoje).first()

    funcionarios_gte = Funcionario.objects.filter(ativo=True).exclude(
        cargo__icontains="Tecsystem"
    ).order_by("nome")

    situacao_funcionarios = []

    for funcionario in funcionarios_gte:
        atividades_func = [a for a in atividades_hoje_todas if a.funcionario_id == funcionario.id]

        ausencia = next(
            (a for a in atividades_func if "abono" in a.tipo.nome.lower() or "férias" in a.tipo.nome.lower() or "ferias" in a.tipo.nome.lower()),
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
        "atividades_hoje": atividades_hoje,
        "proximas_atividades": proximas_atividades[:10],
        "lembretes": lembretes[:10],
        "observacao": observacao,
        "situacao_funcionarios": situacao_funcionarios,
        "total_funcionarios": len(situacao_funcionarios),
        "pagina_atual": "dashboard",
    }

    return render(request, "agenda/dashboard.html", contexto)
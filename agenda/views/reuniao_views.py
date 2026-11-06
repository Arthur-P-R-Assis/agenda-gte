from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.dateparse import parse_date, parse_time
from django.views.decorators.http import require_POST

from agenda.models import ReservaSala, LogSistema
from agenda.utils import e_administrador, limites_mes, parse_mes, registrar_log

# As mensagens desta tela levam esta tag. Assim, mensagens geradas em outras
# telas (ex.: painel do administrador) nunca aparecem aqui por engano.
TAG_MENSAGEM = "sala"


def _msg(request, nivel, texto):
    messages.add_message(request, nivel, texto, extra_tags=TAG_MENSAGEM)


def _mensagens_da_sala(request):
    """
    Devolve só as mensagens da Sala de Reunião.

    Percorrer o storage marca todas as mensagens pendentes como lidas; as que
    pertencem a outras telas são descartadas aqui em vez de vazarem para esta.
    """
    return [
        m for m in messages.get_messages(request)
        if TAG_MENSAGEM in (m.extra_tags or "").split()
    ]


@login_required(login_url="login")
def sala_reuniao(request):
    hoje = timezone.localdate()
    data_mes = parse_mes(request.GET.get("mes"), hoje)
    primeiro_dia, ultimo_dia = limites_mes(data_mes)

    reservas_mes = ReservaSala.objects.filter(
        data__range=(primeiro_dia, ultimo_dia)
    ).order_by("data", "hora_inicio")

    reservas_por_dia = {}
    for r in reservas_mes:
        reservas_por_dia.setdefault(r.data.day, []).append(r)

    primeiro_dia_semana = (primeiro_dia.weekday() + 1) % 7
    dias = [
        {
            "numero": numero,
            "data": data_mes.replace(day=numero),
            "reservas": reservas_por_dia.get(numero, []),
        }
        for numero in range(1, ultimo_dia.day + 1)
    ]

    espacos_inicio = [None] * primeiro_dia_semana
    espacos_fim = (7 - ((len(espacos_inicio) + len(dias)) % 7)) % 7

    calendario = espacos_inicio + dias + [None] * espacos_fim
    semanas = [calendario[i:i + 7] for i in range(0, len(calendario), 7)]

    # Lista de gestão: últimos 60 dias em diante, para não crescer sem limite.
    todas_reservas = ReservaSala.objects.filter(
        data__gte=hoje - timedelta(days=60)
    ).order_by("-data", "-hora_inicio")

    contexto = {
        "data_mes": data_mes,
        "semanas": semanas,
        "mes_anterior": (primeiro_dia - timedelta(days=1)).replace(day=1),
        "mes_seguinte": ultimo_dia + timedelta(days=1),
        "hoje": hoje,
        "todas_reservas": todas_reservas,
        "mensagens_sala": _mensagens_da_sala(request),
        "pagina_atual": "sala_reuniao",
        "e_admin": e_administrador(request.user),
    }

    return render(request, "agenda/sala_reuniao.html", contexto)


@login_required(login_url="login")
@require_POST
@transaction.atomic
def salvar_reserva_sala(request):
    reserva_id = request.POST.get("reserva_id")
    solicitante = request.POST.get("solicitante", "").strip()
    titulo = request.POST.get("titulo", "").strip()
    data_str = request.POST.get("data")
    hora_inicio_str = request.POST.get("hora_inicio")
    hora_fim_str = request.POST.get("hora_fim")
    observacao = request.POST.get("observacao", "").strip()

    if not all([solicitante, titulo, data_str, hora_inicio_str, hora_fim_str]):
        _msg(request, messages.ERROR, "Por favor, preencha todos os campos obrigatórios do agendamento.")
        return redirect("sala_reuniao")

    data_obj = parse_date(data_str)
    hora_inicio_obj = parse_time(hora_inicio_str)
    hora_fim_obj = parse_time(hora_fim_str)

    if not data_obj or not hora_inicio_obj or not hora_fim_obj:
        _msg(request, messages.ERROR, "Formato de data ou hora inválido.")
        return redirect("sala_reuniao")

    if hora_inicio_obj >= hora_fim_obj:
        _msg(request, messages.ERROR, "A hora de término deve ser posterior à hora de início.")
        return redirect("sala_reuniao")

    conflitos = ReservaSala.objects.filter(
        data=data_obj,
        hora_inicio__lt=hora_fim_obj,
        hora_fim__gt=hora_inicio_obj
    )
    if reserva_id:
        conflitos = conflitos.exclude(pk=reserva_id)

    conflito_item = conflitos.first()
    if conflito_item:
        _msg(
            request,
            messages.ERROR,
            f"Conflito de Horário! A Sala de Reunião já está reservada no dia "
            f"{data_obj:%d/%m/%Y} das {conflito_item.hora_inicio:%H:%M} "
            f"às {conflito_item.hora_fim:%H:%M} por '{conflito_item.titulo}' ({conflito_item.solicitante})."
        )
        return redirect("sala_reuniao")

    campos = {
        "solicitante": solicitante,
        "titulo": titulo,
        "data": data_obj,
        "hora_inicio": hora_inicio_obj,
        "hora_fim": hora_fim_obj,
        "observacao": observacao,
    }

    if reserva_id:
        reserva = get_object_or_404(ReservaSala, pk=reserva_id)
        for campo, valor in campos.items():
            setattr(reserva, campo, valor)
        reserva.save()

        registrar_log(
            request.user,
            LogSistema.ACTION_EDICAO,
            "Sala de Reunião",
            f"Atualizou a reserva '{titulo}' para {data_obj:%d/%m/%Y}"
        )
        _msg(request, messages.SUCCESS, "Reserva da Sala de Reunião atualizada com sucesso!")
    else:
        ReservaSala.objects.create(**campos)
        registrar_log(
            request.user,
            LogSistema.ACTION_CRIACAO,
            "Sala de Reunião",
            f"Agendou a reserva '{titulo}' ({solicitante}) para {data_obj:%d/%m/%Y}"
        )
        _msg(request, messages.SUCCESS, "Reunião agendada com sucesso!")

    return redirect("sala_reuniao")


@login_required(login_url="login")
@require_POST
@transaction.atomic
def excluir_reserva_sala(request, pk):
    reserva = get_object_or_404(ReservaSala, pk=pk)
    titulo = reserva.titulo
    data_res = reserva.data.strftime("%d/%m/%Y")
    reserva.delete()

    registrar_log(
        request.user,
        LogSistema.ACTION_EXCLUSAO,
        "Sala de Reunião",
        f"Excluiu a reserva '{titulo}' do dia {data_res}"
    )
    _msg(request, messages.SUCCESS, "Reserva excluída com sucesso.")
    return redirect(f"{reverse('sala_reuniao')}#gestao")
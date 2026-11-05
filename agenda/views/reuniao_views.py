from datetime import date, timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.dateparse import parse_date, parse_time

from agenda.models import ReservaSala, LogSistema
from agenda.utils import e_administrador, registrar_log


@login_required(login_url="login")
def sala_reuniao(request):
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

    reservas_mes = ReservaSala.objects.filter(
        data__range=(primeiro_dia, ultimo_dia)
    ).order_by("data", "hora_inicio")

    reservas_por_dia = {}
    for r in reservas_mes:
        reservas_por_dia.setdefault(r.data.day, []).append(r)

    primeiro_dia_semana = (primeiro_dia.weekday() + 1) % 7
    dias = []

    for numero in range(1, ultimo_dia.day + 1):
        data_atual = date(data_mes.year, data_mes.month, numero)
        dias.append({
            "numero": numero,
            "data": data_atual,
            "reservas": reservas_por_dia.get(numero, []),
        })

    espacos_inicio = [None] * primeiro_dia_semana
    total_celulas = len(espacos_inicio) + len(dias)
    espacos_fim = (7 - (total_celulas % 7)) % 7

    calendario = espacos_inicio + dias + [None] * espacos_fim
    semanas = [calendario[i:i + 7] for i in range(0, len(calendario), 7)]

    # Antes: todas as reservas da história. Agora: últimos 60 dias em diante,
    # para a lista de gestão não crescer sem limite.
    todas_reservas = ReservaSala.objects.filter(
        data__gte=hoje - timedelta(days=60)
    ).order_by("-data", "-hora_inicio")

    contexto = {
        "data_mes": data_mes,
        "semanas": semanas,
        "mes_anterior": date(data_mes.year - 1, 12, 1) if data_mes.month == 1 else date(data_mes.year, data_mes.month - 1, 1),
        "mes_seguinte": date(data_mes.year + 1, 1, 1) if data_mes.month == 12 else date(data_mes.year, data_mes.month + 1, 1),
        "hoje": hoje,
        "todas_reservas": todas_reservas,
        "pagina_atual": "sala_reuniao",
        "e_admin": e_administrador(request.user),
    }

    return render(request, "agenda/sala_reuniao.html", contexto)


@login_required(login_url="login")
@transaction.atomic
def salvar_reserva_sala(request):
    if request.method == "POST":
        reserva_id = request.POST.get("reserva_id")
        solicitante = request.POST.get("solicitante", "").strip()
        titulo = request.POST.get("titulo", "").strip()
        data_str = request.POST.get("data")
        hora_inicio_str = request.POST.get("hora_inicio")
        hora_fim_str = request.POST.get("hora_fim")
        observacao = request.POST.get("observacao", "").strip()

        if not all([solicitante, titulo, data_str, hora_inicio_str, hora_fim_str]):
            messages.error(request, "Por favor, preencha todos os campos obrigatórios do agendamento.")
            return redirect("sala_reuniao")

        data_obj = parse_date(data_str)
        hora_inicio_obj = parse_time(hora_inicio_str)
        hora_fim_obj = parse_time(hora_fim_str)

        if not data_obj or not hora_inicio_obj or not hora_fim_obj:
            messages.error(request, "Formato de data ou hora inválido.")
            return redirect("sala_reuniao")

        if hora_inicio_obj >= hora_fim_obj:
            messages.error(request, "A hora de término deve ser posterior à hora de início.")
            return redirect("sala_reuniao")

        conflitos = ReservaSala.objects.filter(
            data=data_obj,
            hora_inicio__lt=hora_fim_obj,
            hora_fim__gt=hora_inicio_obj
        )

        if reserva_id:
            conflitos = conflitos.exclude(pk=reserva_id)

        if conflitos.exists():
            conflito_item = conflitos.first()
            messages.error(
                request,
                f"Conflito de Horário! A Sala de Reunião já está reservada no dia "
                f"{data_obj.strftime('%d/%m/%Y')} das {conflito_item.hora_inicio.strftime('%H:%M')} "
                f"às {conflito_item.hora_fim.strftime('%H:%M')} por '{conflito_item.titulo}' ({conflito_item.solicitante})."
            )
            return redirect("sala_reuniao")

        if reserva_id:
            reserva = get_object_or_404(ReservaSala, pk=reserva_id)
            reserva.solicitante = solicitante
            reserva.titulo = titulo
            reserva.data = data_obj
            reserva.hora_inicio = hora_inicio_obj
            reserva.hora_fim = hora_fim_obj
            reserva.observacao = observacao
            reserva.save()

            registrar_log(
                request.user,
                LogSistema.ACTION_EDICAO,
                "Sala de Reunião",
                f"Atualizou a reserva '{titulo}' para {data_obj.strftime('%d/%m/%Y')}"
            )
            messages.success(request, "Reserva da Sala de Reunião atualizada com sucesso!")
        else:
            ReservaSala.objects.create(
                solicitante=solicitante,
                titulo=titulo,
                data=data_obj,
                hora_inicio=hora_inicio_obj,
                hora_fim=hora_fim_obj,
                observacao=observacao
            )
            registrar_log(
                request.user,
                LogSistema.ACTION_CRIACAO,
                "Sala de Reunião",
                f"Agendou a reserva '{titulo}' ({solicitante}) para {data_obj.strftime('%d/%m/%Y')}"
            )
            messages.success(request, "Reunião agendada com sucesso!")

    return redirect("sala_reuniao")


@login_required(login_url="login")
@transaction.atomic
def excluir_reserva_sala(request, pk):
    reserva = get_object_or_404(ReservaSala, pk=pk)
    if request.method == "POST":
        titulo = reserva.titulo
        data_res = reserva.data.strftime("%d/%m/%Y")
        reserva.delete()

        registrar_log(
            request.user,
            LogSistema.ACTION_EXCLUSAO,
            "Sala de Reunião",
            f"Excluiu a reserva '{titulo}' do dia {data_res}"
        )
        messages.success(request, "Reserva excluída com sucesso.")
    return redirect(f"{reverse('sala_reuniao')}#gestao")
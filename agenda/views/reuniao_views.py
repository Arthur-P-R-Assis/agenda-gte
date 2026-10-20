from datetime import date, timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from agenda.models import ReservaSala
from agenda.utils import e_administrador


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

    # REMOVIDO: .select_related("solicitante") pois agora é CharField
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

    # REMOVIDO: .select_related("solicitante")
    todas_reservas = ReservaSala.objects.all().order_by("-data", "-hora_inicio")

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
def salvar_reserva_sala(request):
    if request.method == "POST":
        reserva_id = request.POST.get("reserva_id")
        solicitante = request.POST.get("solicitante", "").strip()
        titulo = request.POST.get("titulo", "").strip()
        data_reserva = request.POST.get("data")
        hora_inicio = request.POST.get("hora_inicio")
        hora_fim = request.POST.get("hora_fim")
        observacao = request.POST.get("observacao", "").strip()

        if reserva_id:
            reserva = get_object_or_404(ReservaSala, pk=reserva_id)
            reserva.solicitante = solicitante
            reserva.titulo = titulo
            reserva.data = data_reserva
            reserva.hora_inicio = hora_inicio
            reserva.hora_fim = hora_fim
            reserva.observacao = observacao
            reserva.save()
            messages.success(request, "Reserva atualizada com sucesso!")
        else:
            ReservaSala.objects.create(
                solicitante=solicitante,
                titulo=titulo,
                data=data_reserva,
                hora_inicio=hora_inicio,
                hora_fim=hora_fim,
                observacao=observacao
            )
            messages.success(request, "Reunião agendada com sucesso!")

    return redirect("sala_reuniao")


@login_required(login_url="login")
def excluir_reserva_sala(request, pk):
    reserva = get_object_or_404(ReservaSala, pk=pk)
    if request.method == "POST":
        reserva.delete()
        messages.success(request, "Reserva excluída com sucesso.")
    return redirect("/sala-reuniao/#gestao")
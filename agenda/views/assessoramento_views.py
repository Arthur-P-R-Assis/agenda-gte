from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from agenda.forms import AssessoramentoForm
from agenda.models import Atividade, LogSistema, OpcaoAssessoramento, RespostaAssessoramento, TipoAtividade
from agenda.utils import e_administrador, registrar_log

SESSAO_ULTIMA = "assessoramento_ultima"


def _resposta_do_usuario(request, pk):
    resposta = get_object_or_404(RespostaAssessoramento, pk=pk)
    if resposta.usuario_id != request.user.id and not e_administrador(request.user):
        raise Http404("Resposta não encontrada.")
    return resposta


def _obter_visitas_tecnicas():
    """Retorna as atividades agendadas como visitas/assessoramento pendentes."""
    return (
        Atividade.objects.exclude(tipo__categoria=TipoAtividade.CATEGORIA_AFASTAMENTO)
        .filter(concluida=False)
        .filter(
            Q(tipo__nome__icontains="visita") |
            Q(tipo__nome__icontains="assessoramento") |
            (~Q(local="") & Q(local__isnull=False))
        )
        .select_related("funcionario", "tipo")
        .order_by("data_inicio", "funcionario__nome")
    )


def _obter_demandas_opcoes():
    """Retorna as opções de demandas ativas para exibição nos formulários e modais."""
    return OpcaoAssessoramento.objects.filter(
        categoria=OpcaoAssessoramento.CATEGORIA_DEMANDA,
        ativo=True
    ).order_by("ordem", "nome").values_list("nome", flat=True)


@login_required(login_url="login")
def assessoramento(request):
    if request.method == "POST":
        form = AssessoramentoForm(request.POST)
        if form.is_valid():
            resposta = form.save(commit=False)
            resposta.usuario = request.user
            resposta.save()
            request.session[SESSAO_ULTIMA] = resposta.pk
            return redirect("assessoramento_enviado", pk=resposta.pk)
    else:
        request.session.pop(SESSAO_ULTIMA, None)
        form = AssessoramentoForm()

    visitas_tecnicas = _obter_visitas_tecnicas()
    demandas_opcoes = _obter_demandas_opcoes()

    return render(request, "agenda/assessoramento_form.html", {
        "form": form,
        "editando": False,
        "pagina_atual": "assessoramento",
        "visitas_tecnicas": visitas_tecnicas,
        "total_visitas": visitas_tecnicas.count(),
        "demandas_opcoes": demandas_opcoes,
    })


@login_required(login_url="login")
def assessoramento_enviado(request, pk):
    resposta = _resposta_do_usuario(request, pk)
    if request.session.get(SESSAO_ULTIMA) != resposta.pk:
        return redirect("assessoramento")

    return render(request, "agenda/assessoramento_enviado.html", {
        "resposta": resposta,
        "editada": request.GET.get("editada") == "1",
        "pagina_atual": "assessoramento",
    })


@login_required(login_url="login")
def assessoramento_editar(request, pk):
    resposta = _resposta_do_usuario(request, pk)

    if request.method == "POST":
        form = AssessoramentoForm(request.POST, instance=resposta)
        if form.is_valid():
            form.save()
            request.session[SESSAO_ULTIMA] = resposta.pk
            return redirect(f"{reverse('assessoramento_enviado', args=[resposta.pk])}?editada=1")
    else:
        form = AssessoramentoForm(instance=resposta)

    visitas_tecnicas = _obter_visitas_tecnicas()
    demandas_opcoes = _obter_demandas_opcoes()

    return render(request, "agenda/assessoramento_form.html", {
        "form": form,
        "editando": True,
        "resposta": resposta,
        "pagina_atual": "assessoramento",
        "visitas_tecnicas": visitas_tecnicas,
        "total_visitas": visitas_tecnicas.count(),
        "demandas_opcoes": demandas_opcoes,
    })


@login_required(login_url="login")
@require_POST
@transaction.atomic
def concluir_visita_tecnica(request, pk):
    """Marca a visita técnica como realizada, salva no assessoramento e mantém no calendário."""
    visita = get_object_or_404(Atividade.objects.select_related("funcionario", "tipo"), pk=pk)
    unidade = visita.local or "Unidade de Ensino"
    data_visita = visita.data_inicio

    usuario_resp = request.user
    if visita.funcionario and getattr(visita.funcionario, "user", None):
        usuario_resp = visita.funcionario.user

    demandas_selecionadas = request.POST.getlist("demandas")
    outro_texto = request.POST.get("outro", "").strip()
    origem = request.POST.get("origem", "Presencial")

    if not demandas_selecionadas and not outro_texto:
        demandas_selecionadas = ["Visita à escola"]

    RespostaAssessoramento.objects.create(
        usuario=usuario_resp,
        unidade=unidade,
        data=data_visita,
        origem=origem,
        demandas=demandas_selecionadas,
        outro=outro_texto,
    )

    visita.concluida = True
    visita.save(update_fields=["concluida"])

    registrar_log(
        request.user,
        LogSistema.ACTION_CRIACAO,
        "Assessoramento",
        f"Concluiu a visita técnica em '{unidade}' ({data_visita:%d/%m/%Y}) e registrou no assessoramento."
    )

    messages.success(
        request,
        f"Visita técnica em '{unidade}' concluída com sucesso e enviada ao assessoramento!"
    )

    return redirect(f"{reverse('assessoramento')}#visitas")


@login_required(login_url="login")
@require_POST
@transaction.atomic
def cancelar_visita_tecnica(request, pk):
    """Cancela e exclui a visita técnica agendada."""
    visita = get_object_or_404(Atividade.objects.select_related("funcionario", "tipo"), pk=pk)
    unidade = visita.local or visita.descricao or "Visita Técnica"
    data_str = visita.data_inicio.strftime("%d/%m/%Y")

    visita.delete()

    registrar_log(
        request.user,
        LogSistema.ACTION_EXCLUSAO,
        "Atividade",
        f"Cancelou/excluiu a visita técnica em '{unidade}' do dia {data_str}."
    )

    messages.success(
        request,
        f"Visita técnica em '{unidade}' ({data_str}) foi cancelada com sucesso."
    )

    return redirect(f"{reverse('assessoramento')}#visitas")
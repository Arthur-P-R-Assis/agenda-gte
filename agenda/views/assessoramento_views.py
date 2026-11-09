from datetime import datetime
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from agenda.assessoramento import carregar_escolas, garantir_opcoes_padrao
from agenda.models import LogSistema, OpcaoAssessoramento, RespostaAssessoramento
from agenda.utils import registrar_log


@login_required(login_url="login")
@transaction.atomic
def assessoramento(request):
    garantir_opcoes_padrao()
    escolas = carregar_escolas()
    opcoes_origem = OpcaoAssessoramento.objects.filter(
        categoria=OpcaoAssessoramento.CATEGORIA_ORIGEM, ativo=True
    ).order_by("ordem", "nome")
    opcoes_demanda = OpcaoAssessoramento.objects.filter(
        categoria=OpcaoAssessoramento.CATEGORIA_DEMANDA, ativo=True
    ).order_by("ordem", "nome")

    if request.method == "POST":
        unidade = request.POST.get("unidade", "").strip()
        data_str = request.POST.get("data", "").strip()
        origem = request.POST.get("origem", "").strip()
        demandas_selecionadas = request.POST.getlist("descricao")

        if not unidade:
            messages.error(request, "Selecione a Unidade de Ensino / Outros Setores.")
        elif not data_str:
            messages.error(request, "Informe a data do assessoramento.")
        elif not origem:
            messages.error(request, "Selecione a Origem do Chamado / Atendimento.")
        elif not demandas_selecionadas:
            messages.error(request, "Selecione ao menos uma Descrição das Atividades / Demandas.")
        else:
            try:
                data_obj = datetime.strptime(data_str, "%Y-%m-%d").date()
            except ValueError:
                messages.error(request, "Data inválida.")
                return redirect("assessoramento")

            resposta = RespostaAssessoramento.objects.create(
                usuario=request.user,
                unidade=unidade,
                data=data_obj,
                origem=origem,
                descricao=demandas_selecionadas,
            )

            registrar_log(
                request.user,
                LogSistema.ACTION_CRIACAO,
                "Assessoramento",
                f"Registrou assessoramento para '{unidade}' no dia {data_obj.strftime('%d/%m/%Y')}"
            )

            return redirect("assessoramento_enviado", pk=resposta.pk)

    contexto = {
        "escolas": escolas,
        "opcoes_origem": opcoes_origem,
        "opcoes_demanda": opcoes_demanda,
        "hoje": timezone.localdate().strftime("%Y-%m-%d"),
        "pagina_atual": "assessoramento",
    }
    return render(request, "agenda/assessoramento.html", contexto)


@login_required(login_url="login")
def assessoramento_enviado(request, pk):
    """Página de confirmação e exibição do resumo do assessoramento enviado."""
    resposta = get_object_or_404(RespostaAssessoramento, pk=pk)
    return render(
        request,
        "agenda/assessoramento_enviado.html",
        {"resposta": resposta, "pagina_atual": "assessoramento"},
    )


@login_required(login_url="login")
@transaction.atomic
def assessoramento_editar(request, pk):
    resposta = get_object_or_404(RespostaAssessoramento, pk=pk)
    garantir_opcoes_padrao()
    escolas = carregar_escolas()
    opcoes_origem = OpcaoAssessoramento.objects.filter(
        categoria=OpcaoAssessoramento.CATEGORIA_ORIGEM, ativo=True
    ).order_by("ordem", "nome")
    opcoes_demanda = OpcaoAssessoramento.objects.filter(
        categoria=OpcaoAssessoramento.CATEGORIA_DEMANDA, ativo=True
    ).order_by("ordem", "nome")

    if request.method == "POST":
        unidade = request.POST.get("unidade", "").strip()
        data_str = request.POST.get("data", "").strip()
        origem = request.POST.get("origem", "").strip()
        demandas_selecionadas = request.POST.getlist("descricao")

        if not unidade:
            messages.error(request, "Selecione a Unidade de Ensino / Outros Setores.")
        elif not data_str:
            messages.error(request, "Informe a data do assessoramento.")
        elif not origem:
            messages.error(request, "Selecione a Origem do Chamado / Atendimento.")
        elif not demandas_selecionadas:
            messages.error(request, "Selecione ao menos uma Descrição das Atividades / Demandas.")
        else:
            try:
                data_obj = datetime.strptime(data_str, "%Y-%m-%d").date()
            except ValueError:
                messages.error(request, "Data inválida.")
                return redirect("assessoramento_editar", pk=pk)

            resposta.unidade = unidade
            resposta.data = data_obj
            resposta.origem = origem
            resposta.descricao = demandas_selecionadas
            resposta.save()

            registrar_log(
                request.user,
                LogSistema.ACTION_EDICAO,
                "Assessoramento",
                f"Editou assessoramento de '{unidade}' no dia {data_obj.strftime('%d/%m/%Y')}"
            )

            return redirect("assessoramento_enviado", pk=resposta.pk)

    contexto = {
        "resposta": resposta,
        "escolas": escolas,
        "opcoes_origem": opcoes_origem,
        "opcoes_demanda": opcoes_demanda,
        "pagina_atual": "assessoramento",
    }
    return render(request, "agenda/assessoramento.html", contexto)
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from agenda.forms import AtividadeForm
from agenda.models import Atividade, LogSistema, ObservacaoGeral
from agenda.utils import registrar_log


@login_required(login_url="login")
def adicionar_atividade(request):
    # Captura o parâmetro 'next' da URL ou a página de onde o utilizador veio (HTTP_REFERER)
    next_url = request.POST.get("next_url") or request.GET.get("next") or request.META.get("HTTP_REFERER") or "/"

    if request.method == "POST":
        form = AtividadeForm(request.POST)
        if form.is_valid():
            atividade = form.save()
            if atividade.funcionario:
                nome_alvo = f"para {atividade.funcionario.nome}"
            else:
                nome_alvo = f"global/feriado ({atividade.descricao or atividade.tipo.nome})"

            registrar_log(
                request.user,
                LogSistema.ACTION_CRIACAO,
                "Atividade",
                f"Cadastrou atividade '{atividade.tipo.nome}' {nome_alvo} no dia {atividade.data_inicio:%d/%m/%Y}"
            )

            # Redireciona para a página de origem se existir
            redirect_to = request.POST.get("next_url") or request.GET.get("next")
            if redirect_to:
                return redirect(redirect_to)
            return redirect(f"/?data={atividade.data_inicio:%Y-%m-%d}")
    else:
        data = request.GET.get("data")
        form = AtividadeForm(initial={"data_inicio": data}) if data else AtividadeForm()

    return render(
        request,
        "agenda/atividade_form.html",
        {
            "form": form,
            "titulo": "Adicionar atividade",
            "cancel_url": next_url,
            "next_url": next_url,
        }
    )


@login_required(login_url="login")
def editar_atividade(request, pk):
    atividade = get_object_or_404(Atividade, pk=pk)
    # Captura o parâmetro 'next' ou a página anterior
    next_url = (
        request.POST.get("next_url")
        or request.GET.get("next")
        or request.META.get("HTTP_REFERER")
        or f"/?data={atividade.data_inicio:%Y-%m-%d}"
    )

    if request.method == "POST":
        form = AtividadeForm(request.POST, instance=atividade)
        if form.is_valid():
            atividade = form.save()
            if atividade.funcionario:
                nome_alvo = f"{atividade.funcionario.nome}"
            else:
                nome_alvo = f"global/feriado ({atividade.descricao or atividade.tipo.nome})"

            registrar_log(
                request.user,
                LogSistema.ACTION_EDICAO,
                "Atividade",
                f"Atualizou a atividade ID #{atividade.pk} ({atividade.tipo.nome} - {nome_alvo})"
            )

            # Redireciona para a página de origem se enviada no formulário
            redirect_to = request.POST.get("next_url") or request.GET.get("next")
            if redirect_to:
                return redirect(redirect_to)
            return redirect(f"/?data={atividade.data_inicio:%Y-%m-%d}")
    else:
        form = AtividadeForm(instance=atividade)

    return render(
        request,
        "agenda/atividade_form.html",
        {
            "form": form,
            "titulo": "Editar atividade",
            "atividade": atividade,
            "cancel_url": next_url,
            "next_url": next_url,
        }
    )


@login_required(login_url="login")
def excluir_atividade(request, pk):
    atividade = get_object_or_404(Atividade, pk=pk)
    next_url = request.POST.get("next") or request.GET.get("next") or request.META.get("HTTP_REFERER")

    if request.method == "POST":
        data = atividade.data_inicio
        if atividade.funcionario:
            nome_alvo = f"de {atividade.funcionario.nome}"
        else:
            nome_alvo = f"global/feriado ({atividade.descricao or atividade.tipo.nome})"

        desc_log = f"Removeu a atividade '{atividade.tipo.nome}' {nome_alvo} do dia {data:%d/%m/%Y}"
        atividade.delete()
        registrar_log(request.user, LogSistema.ACTION_EXCLUSAO, "Atividade", desc_log)

        if next_url and next_url != request.path:
            return redirect(next_url)
        return redirect(f"/?data={data:%Y-%m-%d}")

    return render(
        request,
        "agenda/atividade_confirmar_exclusao.html",
        {
            "atividade": atividade,
            "cancel_url": next_url or f"/?data={atividade.data_inicio:%Y-%m-%d}",
        }
    )


@login_required(login_url="login")
def editar_observacao(request, data):
    observacao = ObservacaoGeral.objects.filter(data=data).first()
    next_url = request.POST.get("next") or request.GET.get("next") or request.META.get("HTTP_REFERER") or f"/?data={data}"

    if request.method == "POST":
        texto = request.POST.get("texto", "").strip()
        if texto:
            observacao, criada = ObservacaoGeral.objects.get_or_create(data=data)
            observacao.texto = texto
            observacao.save()
            acao = LogSistema.ACTION_CRIACAO if criada else LogSistema.ACTION_EDICAO
            registrar_log(request.user, acao, "Observação Geral", f"Observação do dia {data} atualizada: '{texto[:50]}...'")
        else:
            if observacao:
                observacao.delete()
                registrar_log(request.user, LogSistema.ACTION_EXCLUSAO, "Observação Geral", f"Excluiu a observação do dia {data}")
        return redirect(next_url)

    return render(
        request,
        "agenda/observacao_form.html",
        {
            "observacao": observacao,
            "data": data,
            "cancel_url": next_url,
        }
    )
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from agenda.forms import AtividadeForm
from agenda.models import Atividade, LogSistema, ObservacaoGeral
from agenda.utils import registrar_log

@login_required(login_url="login")
def adicionar_atividade(request):
    next_url = request.GET.get('next') or request.POST.get('next_url') or request.META.get('HTTP_REFERER') or reverse('agenda_dia')

    if request.method == "POST":
        form = AtividadeForm(request.POST)
        if form.is_valid():
            atividade = form.save()
            registrar_log(
                request.user,
                LogSistema.ACTION_CRIACAO,
                "Atividade",
                f"Cadastrou atividade '{atividade.tipo.nome}' para {atividade.funcionario.nome} no dia {atividade.data_inicio:%d/%m/%Y}"
            )
            if next_url and ('/mes/' in next_url or 'mes=' in next_url):
                return redirect(next_url)
            return redirect(f"/?data={atividade.data_inicio:%Y-%m-%d}")
    else:
        data = request.GET.get("data")
        form = AtividadeForm(initial={"data_inicio": data}) if data else AtividadeForm()

    contexto = {
        "form": form,
        "titulo": "Adicionar atividade",
        "cancel_url": next_url,
    }
    return render(request, "agenda/atividade_form.html", contexto)


@login_required(login_url="login")
def editar_atividade(request, pk):
    atividade = get_object_or_404(Atividade, pk=pk)
    next_url = request.GET.get('next') or request.POST.get('next_url') or request.META.get('HTTP_REFERER') or reverse('agenda_dia')

    if request.method == "POST":
        form = AtividadeForm(request.POST, instance=atividade)
        if form.is_valid():
            atividade = form.save()
            registrar_log(
                request.user,
                LogSistema.ACTION_EDICAO,
                "Atividade",
                f"Atualizou a atividade ID #{atividade.pk} ({atividade.tipo.nome} - {atividade.funcionario.nome})"
            )
            if next_url and ('/mes/' in next_url or 'mes=' in next_url):
                return redirect(next_url)
            return redirect(f"/?data={atividade.data_inicio:%Y-%m-%d}")
    else:
        form = AtividadeForm(instance=atividade)

    contexto = {
        "form": form,
        "titulo": "Editar atividade",
        "atividade": atividade,
        "cancel_url": next_url,
    }
    return render(request, "agenda/atividade_form.html", contexto)


@login_required(login_url="login")
def excluir_atividade(request, pk):
    atividade = get_object_or_404(Atividade, pk=pk)

    if request.method == "POST":
        data = atividade.data_inicio
        desc_log = f"Removeu a atividade '{atividade.tipo.nome}' de {atividade.funcionario.nome} do dia {atividade.data_inicio:%d/%m/%Y}"
        atividade.delete()
        registrar_log(request.user, LogSistema.ACTION_EXCLUSAO, "Atividade", desc_log)
        return redirect(f"/?data={data:%Y-%m-%d}")

    return render(request, "agenda/atividade_confirmar_exclusao.html", {"atividade": atividade})


@login_required(login_url="login")
def editar_observacao(request, data):
    observacao = ObservacaoGeral.objects.filter(data=data).first()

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
        return redirect(f"/?data={data}")

    return render(request, "agenda/observacao_form.html", {"observacao": observacao, "data": data})
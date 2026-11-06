from urllib.parse import urlparse

from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.dateparse import parse_date
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from agenda.forms import AtividadeForm
from agenda.models import Atividade, LogSistema, ObservacaoGeral
from agenda.utils import registrar_log, url_agenda_dia


def _destino_informado(request):
    """
    Devolve a URL de retorno informada pelo usuário (campo `next_url`/`next`),
    ou None quando não houver uma válida.

    - Só aceita URLs do próprio site (evita open redirect).
    - O HTTP_REFERER só é considerado em requisições GET (é a forma de saber de
      onde o usuário veio). Num POST ele aponta para o próprio formulário, o que
      causava o redirecionamento errado depois de salvar/excluir.
    - Ignora URLs que apontam para a própria página atual.
    """
    candidatos = [
        request.POST.get("next_url"),
        request.POST.get("next"),
        request.GET.get("next"),
    ]
    if request.method == "GET":
        candidatos.append(request.META.get("HTTP_REFERER"))

    for url in candidatos:
        if not url:
            continue
        if not url_has_allowed_host_and_scheme(
            url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
        ):
            continue
        if urlparse(url).path == request.path:
            continue
        return url
    return None


def _alvo(atividade, preposicao=""):
    """Texto usado nos logs para identificar o dono da atividade."""
    if atividade.funcionario:
        return f"{preposicao} {atividade.funcionario.nome}".strip()
    return f"global/feriado ({atividade.descricao or atividade.tipo.nome})"


@login_required(login_url="login")
def adicionar_atividade(request):
    data_param = request.GET.get("data")
    next_url = _destino_informado(request)

    if request.method == "POST":
        form = AtividadeForm(request.POST)
        if form.is_valid():
            atividade = form.save()
            registrar_log(
                request.user,
                LogSistema.ACTION_CRIACAO,
                "Atividade",
                f"Cadastrou atividade '{atividade.tipo.nome}' {_alvo(atividade, 'para')} "
                f"no dia {atividade.data_inicio:%d/%m/%Y}"
            )
            return redirect(next_url or url_agenda_dia(atividade.data_inicio))
    else:
        form = AtividadeForm(initial={"data_inicio": data_param}) if data_param else AtividadeForm()

    return render(
        request,
        "agenda/atividade_form.html",
        {
            "form": form,
            "titulo": "Adicionar atividade",
            "cancel_url": next_url or url_agenda_dia(data_param),
            "next_url": next_url or "",
        }
    )


@login_required(login_url="login")
def editar_atividade(request, pk):
    atividade = get_object_or_404(Atividade.objects.select_related("funcionario", "tipo"), pk=pk)
    next_url = _destino_informado(request)

    if request.method == "POST":
        form = AtividadeForm(request.POST, instance=atividade)
        if form.is_valid():
            atividade = form.save()
            registrar_log(
                request.user,
                LogSistema.ACTION_EDICAO,
                "Atividade",
                f"Atualizou a atividade ID #{atividade.pk} ({atividade.tipo.nome} - {_alvo(atividade)})"
            )
            return redirect(next_url or url_agenda_dia(atividade.data_inicio))
    else:
        form = AtividadeForm(instance=atividade)

    return render(
        request,
        "agenda/atividade_form.html",
        {
            "form": form,
            "titulo": "Editar atividade",
            "atividade": atividade,
            "cancel_url": next_url or url_agenda_dia(atividade.data_inicio),
            "next_url": next_url or "",
        }
    )


@login_required(login_url="login")
def excluir_atividade(request, pk):
    atividade = get_object_or_404(Atividade.objects.select_related("funcionario", "tipo"), pk=pk)
    next_url = _destino_informado(request)

    if request.method == "POST":
        data = atividade.data_inicio
        desc_log = (
            f"Removeu a atividade '{atividade.tipo.nome}' {_alvo(atividade, 'de')} "
            f"do dia {data:%d/%m/%Y}"
        )
        atividade.delete()
        registrar_log(request.user, LogSistema.ACTION_EXCLUSAO, "Atividade", desc_log)
        return redirect(next_url or url_agenda_dia(data))

    return render(
        request,
        "agenda/atividade_confirmar_exclusao.html",
        {
            "atividade": atividade,
            "cancel_url": next_url or url_agenda_dia(atividade.data_inicio),
            "next_url": next_url or "",
        }
    )


@login_required(login_url="login")
@require_POST
def excluir_observacao(request, data):
    """Apaga a observação geral de um dia e volta para a tela de onde o usuário veio."""
    data_obj = parse_date(data)
    if data_obj is None:
        raise Http404("Data inválida.")

    observacao = get_object_or_404(ObservacaoGeral, data=data_obj)
    observacao.delete()
    registrar_log(
        request.user,
        LogSistema.ACTION_EXCLUSAO,
        "Observação Geral",
        f"Excluiu a observação do dia {data_obj:%d/%m/%Y}"
    )
    return redirect(_destino_informado(request) or url_agenda_dia(data_obj))


@login_required(login_url="login")
def editar_observacao(request, data):
    data_obj = parse_date(data)
    if data_obj is None:
        raise Http404("Data inválida.")

    observacao = ObservacaoGeral.objects.filter(data=data_obj).first()
    next_url = _destino_informado(request)

    if request.method == "POST":
        texto = request.POST.get("texto", "").strip()
        if texto:
            observacao, criada = ObservacaoGeral.objects.update_or_create(
                data=data_obj, defaults={"texto": texto}
            )
            acao = LogSistema.ACTION_CRIACAO if criada else LogSistema.ACTION_EDICAO
            registrar_log(
                request.user,
                acao,
                "Observação Geral",
                f"Observação do dia {data_obj:%d/%m/%Y} atualizada: '{texto[:50]}...'"
            )
        elif observacao:
            observacao.delete()
            registrar_log(
                request.user,
                LogSistema.ACTION_EXCLUSAO,
                "Observação Geral",
                f"Excluiu a observação do dia {data_obj:%d/%m/%Y}"
            )
        return redirect(next_url or url_agenda_dia(data_obj))

    return render(
        request,
        "agenda/observacao_form.html",
        {
            "observacao": observacao,
            "data": data_obj,
            "cancel_url": next_url or url_agenda_dia(data_obj),
            "next_url": next_url or "",
        }
    )
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from agenda.forms import AssessoramentoForm
from agenda.models import RespostaAssessoramento
from agenda.utils import e_administrador

# Guarda na sessão qual resposta acabou de ser enviada. Só enquanto isso vale a
# tela de confirmação; ao abrir o menu "Assessoramento" de novo, volta o formulário em branco.
SESSAO_ULTIMA = "assessoramento_ultima"


def _resposta_do_usuario(request, pk):
    resposta = get_object_or_404(RespostaAssessoramento, pk=pk)
    if resposta.usuario_id != request.user.id and not e_administrador(request.user):
        raise Http404("Resposta não encontrada.")
    return resposta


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
        # Voltar para a tela = formulário original, sempre em branco
        request.session.pop(SESSAO_ULTIMA, None)
        form = AssessoramentoForm()

    return render(request, "agenda/assessoramento_form.html", {
        "form": form,
        "editando": False,
        "pagina_atual": "assessoramento",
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

    return render(request, "agenda/assessoramento_form.html", {
        "form": form,
        "editando": True,
        "resposta": resposta,
        "pagina_atual": "assessoramento",
    })

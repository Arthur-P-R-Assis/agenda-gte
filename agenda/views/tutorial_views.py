# agenda/views/tutorial_views.py
import json

from django.contrib.auth.decorators import login_required
from django.http import Http404, JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from ..models import ProgressoTutorial
from ..tutoriais_data import (
    CATEGORIAS_TUTORIAIS,
    get_navegacao_tutorial,
    get_todos_tutoriais,
    get_tutorial_por_slug,
)


@login_required(login_url="login")
def lista_tutoriais(request):
    """Renderiza a central de tutoriais com o progresso salvo na conta do usuário."""
    tutoriais_base = get_todos_tutoriais()
    progressos_qs = ProgressoTutorial.objects.filter(
        usuario=request.user,
        concluido=True,
    )
    progresso_map = {p.tutorial_slug: p for p in progressos_qs}

    tutoriais = []
    concluidos_count = 0
    for tut in tutoriais_base:
        prog = progresso_map.get(tut["slug"])
        if prog:
            concluidos_count += 1
        tutoriais.append({**tut, "progresso": prog})

    total_tutoriais = len(tutoriais)
    total_etapas = sum(len(t["simulador"]["etapas"]) for t in tutoriais)
    percentual_geral = (
        round((concluidos_count / total_tutoriais) * 100) if total_tutoriais > 0 else 0
    )

    context = {
        "pagina_atual": "tutoriais",
        "tutoriais": tutoriais,
        "categorias": CATEGORIAS_TUTORIAIS,
        "total_tutoriais": total_tutoriais,
        "total_etapas": total_etapas,
        "concluidos_count": concluidos_count,
        "percentual_geral": percentual_geral,
    }
    return render(request, "agenda/tutoriais.html", context)


@login_required(login_url="login")
def detalhe_tutorial(request, slug):
    """Renderiza o simulador interativo (Aba 1) e o guia passo a passo (Aba 2)."""
    tutorial = get_tutorial_por_slug(slug)
    if not tutorial:
        raise Http404("Módulo de tutorial não encontrado.")

    tutorial_anterior, tutorial_proximo = get_navegacao_tutorial(slug)
    progresso = ProgressoTutorial.objects.filter(
        usuario=request.user,
        tutorial_slug=slug,
    ).first()

    context = {
        "pagina_atual": "tutoriais",
        "tutorial": tutorial,
        "progresso": progresso,
        "tutorial_anterior": tutorial_anterior,
        "tutorial_proximo": tutorial_proximo,
        "total_etapas_simulador": len(tutorial["simulador"]["etapas"]),
        "total_passos_guia": len(tutorial["guia"]["passos"]),
    }
    return render(request, "agenda/tutorial_detalhe.html", context)


@login_required(login_url="login")
@require_POST
def salvar_progresso_tutorial(request, slug):
    """Salva ou atualiza no banco de dados a conclusão do simulador pelo usuário."""
    tutorial = get_tutorial_por_slug(slug)
    if not tutorial:
        return JsonResponse({"ok": False, "erro": "Tutorial não encontrado."}, status=404)

    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"ok": False, "erro": "JSON inválido."}, status=400)

    total_etapas = len(tutorial["simulador"]["etapas"])
    try:
        acertos = int(payload.get("acertos", 0))
    except (TypeError, ValueError):
        acertos = 0

    acertos = max(0, min(acertos, total_etapas))
    percentual = round((acertos / total_etapas) * 100) if total_etapas > 0 else 100

    progresso, criado = ProgressoTutorial.objects.get_or_create(
        usuario=request.user,
        tutorial_slug=slug,
        defaults={
            "concluido": True,
            "melhor_percentual": percentual,
            "ultimo_percentual": percentual,
            "acertos": acertos,
            "total_etapas": total_etapas,
            "tentativas": 1,
        },
    )

    if not criado:
        progresso.concluido = True
        progresso.ultimo_percentual = percentual
        progresso.melhor_percentual = max(progresso.melhor_percentual, percentual)
        progresso.acertos = acertos
        progresso.total_etapas = total_etapas
        progresso.tentativas += 1
        progresso.save()

    return JsonResponse(
        {
            "ok": True,
            "concluido": progresso.concluido,
            "melhor_percentual": progresso.melhor_percentual,
            "ultimo_percentual": progresso.ultimo_percentual,
            "tentativas": progresso.tentativas,
        }
    )
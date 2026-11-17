# agenda/views/tutorial_views.py
import json

from django.contrib.auth.decorators import login_required
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from ..models import (
    CategoriaTutorial,
    ProgressoTutorial,
    TutorialModulo,
    garantir_tutoriais_iniciais,
)
from ..utils import e_administrador


@login_required(login_url="login")
def lista_tutoriais(request):
    """Renderiza a central de tutoriais com o progresso salvo na conta do usuário."""
    garantir_tutoriais_iniciais()

    modulos_qs = TutorialModulo.objects.select_related("categoria").filter(ativo=True)
    categorias_db = CategoriaTutorial.objects.all()

    categorias = [{"slug": "todas", "nome": "Todas as Rotinas", "icone": "bi-grid"}]
    for c in categorias_db:
        categorias.append({"slug": c.nome, "nome": c.nome, "icone": c.icone})

    progressos_qs = ProgressoTutorial.objects.filter(
        usuario=request.user,
        concluido=True,
    )
    progresso_map = {p.tutorial_slug: p for p in progressos_qs}

    tutoriais = []
    concluidos_count = 0
    for idx, mod in enumerate(modulos_qs, start=1):
        tut = mod.to_dict()
        tut["numero"] = idx
        prog = progresso_map.get(mod.slug)
        if prog:
            concluidos_count += 1
        tutoriais.append({**tut, "progresso": prog})

    total_tutoriais = len(tutoriais)
    total_etapas = sum(len(t["simulador"].get("etapas", [])) for t in tutoriais)
    percentual_geral = (
        round((concluidos_count / total_tutoriais) * 100) if total_tutoriais > 0 else 0
    )

    context = {
        "pagina_atual": "tutoriais",
        "tutoriais": tutoriais,
        "categorias": categorias,
        "total_tutoriais": total_tutoriais,
        "total_etapas": total_etapas,
        "concluidos_count": concluidos_count,
        "percentual_geral": percentual_geral,
    }
    return render(request, "agenda/tutoriais.html", context)


@login_required(login_url="login")
def detalhe_tutorial(request, slug):
    """Renderiza o simulador interativo (Aba 1) e o guia passo a passo (Aba 2)."""
    garantir_tutoriais_iniciais()

    modulos = list(TutorialModulo.objects.select_related("categoria").filter(ativo=True))
    idx_atual = next((i for i, m in enumerate(modulos) if m.slug == slug), None)
    tutorial_oculto = False

    if idx_atual is None:
        if e_administrador(request.user):
            mod_oculto = get_object_or_404(
                TutorialModulo.objects.select_related("categoria"), slug=slug
            )
            tutorial = mod_oculto.to_dict()
            tutorial_oculto = True
            tutorial_anterior = None
            tutorial_proximo = None
        else:
            raise Http404("Módulo de tutorial não encontrado.")
    else:
        tutorial = modulos[idx_atual].to_dict()
        tutorial["numero"] = idx_atual + 1

        if idx_atual > 0:
            tutorial_anterior = modulos[idx_atual - 1].to_dict()
            tutorial_anterior["numero"] = idx_atual
        else:
            tutorial_anterior = None

        if idx_atual + 1 < len(modulos):
            tutorial_proximo = modulos[idx_atual + 1].to_dict()
            tutorial_proximo["numero"] = idx_atual + 2
        else:
            tutorial_proximo = None

    progresso = ProgressoTutorial.objects.filter(
        usuario=request.user,
        tutorial_slug=slug,
    ).first()

    context = {
        "pagina_atual": "tutoriais",
        "tutorial": tutorial,
        "tutorial_oculto": tutorial_oculto,
        "progresso": progresso,
        "tutorial_anterior": tutorial_anterior,
        "tutorial_proximo": tutorial_proximo,
        "total_etapas_simulador": len(tutorial["simulador"].get("etapas", [])),
        "total_passos_guia": len(tutorial["guia"].get("passos", [])),
    }
    return render(request, "agenda/tutorial_detalhe.html", context)


@login_required(login_url="login")
@require_POST
def salvar_progresso_tutorial(request, slug):
    """Salva ou atualiza no banco de dados a conclusão do simulador pelo usuário."""
    garantir_tutoriais_iniciais()

    modulo = TutorialModulo.objects.filter(slug=slug).first()
    if not modulo:
        return JsonResponse({"ok": False, "erro": "Tutorial não encontrado."}, status=404)

    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"ok": False, "erro": "JSON inválido."}, status=400)

    total_etapas = len((modulo.simulador or {}).get("etapas", []))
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
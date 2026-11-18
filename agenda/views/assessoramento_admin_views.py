from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.db import transaction
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from agenda.assessoramento import garantir_opcoes_padrao
from agenda.models import LogSistema, OpcaoAssessoramento, RespostaAssessoramento
from agenda.relatorio_assessoramento import gerar_xlsx_assessoramento
from agenda.utils import e_administrador, registrar_log

TAG_MENSAGEM = "assessoramento"
CATEGORIAS_VALIDAS = {c for c, _ in OpcaoAssessoramento.CATEGORIA_CHOICES}


def _msg(request, nivel, texto):
    messages.add_message(request, nivel, texto, extra_tags=TAG_MENSAGEM)


def _voltar():
    return redirect(f"{reverse('painel_admin')}#assessoramento")


def _nome_duplicado(categoria, nome, ignorar_pk=None):
    qs = OpcaoAssessoramento.objects.filter(categoria=categoria, nome__iexact=nome)
    if ignorar_pk:
        qs = qs.exclude(pk=ignorar_pk)
    return qs.exists()


def _reordenar_opcoes_ativas_primeiro(categoria, opcoes_ordenadas=None):
    """Mantém as opções ativas numeradas em sequência (1, 2, 3...) e as ocultas ao final."""
    if opcoes_ordenadas is None:
        opcoes_ordenadas = list(
            OpcaoAssessoramento.objects.filter(categoria=categoria).order_by("ordem", "nome", "id")
        )
    ativos = [o for o in opcoes_ordenadas if o.ativo]
    ocultos = [o for o in opcoes_ordenadas if not o.ativo]

    alterados = []
    for pos, o in enumerate(ativos + ocultos, start=1):
        if o.ordem != pos:
            o.ordem = pos
            alterados.append(o)
    if alterados:
        OpcaoAssessoramento.objects.bulk_update(alterados, ["ordem"])


@user_passes_test(e_administrador, login_url="login")
@require_POST
@transaction.atomic
def gerenciar_opcoes_assessoramento(request):
    """Criar, renomear, ocultar/exibir, reordenar e excluir opções do formulário."""
    garantir_opcoes_padrao()
    acao = request.POST.get("acao")
    categoria = request.POST.get("categoria")

    if acao == "criar":
        nome = request.POST.get("nome", "").strip()
        if categoria not in CATEGORIAS_VALIDAS or not nome:
            _msg(request, messages.ERROR, "Informe o texto da opção.")
        elif len(nome) > 255:
            _msg(request, messages.ERROR, "O texto da opção deve ter no máximo 255 caracteres.")
        elif _nome_duplicado(categoria, nome):
            _msg(request, messages.ERROR, f"A opção '{nome}' já existe nesta lista.")
        else:
            ultima = (
                OpcaoAssessoramento.objects.filter(categoria=categoria)
                .order_by("-ordem").values_list("ordem", flat=True).first() or 0
            )
            OpcaoAssessoramento.objects.create(categoria=categoria, nome=nome, ordem=ultima + 1)
            _reordenar_opcoes_ativas_primeiro(categoria)
            registrar_log(request.user, LogSistema.ACTION_CRIACAO, "Opção de Assessoramento",
                          f"Criou a opção '{nome}'")
            _msg(request, messages.SUCCESS, f"Opção '{nome}' adicionada ao formulário.")
        return _voltar()

    elif acao == "reordenar":
        raw_ids = (request.POST.get("ordem_ids") or "").strip()
        ids = [int(x) for x in raw_ids.split(",") if x.strip().isdigit()]

        if ids and categoria in CATEGORIAS_VALIDAS:
            todos = list(
                OpcaoAssessoramento.objects.filter(categoria=categoria).order_by("ordem", "nome", "id")
            )
            mapa = {o.pk: o for o in todos}
            vistos = set(ids)
            ordenados = [mapa[pk] for pk in dict.fromkeys(ids) if pk in mapa]
            restantes = [o for o in todos if o.pk not in vistos]
            _reordenar_opcoes_ativas_primeiro(categoria, ordenados + restantes)

        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return JsonResponse({"ok": True})
        return _voltar()

    opcao = get_object_or_404(OpcaoAssessoramento, pk=request.POST.get("opcao_id") or 0)

    if acao == "editar":
        novo_nome = request.POST.get("nome", "").strip()
        if not novo_nome or len(novo_nome) > 255:
            _msg(request, messages.ERROR, "Informe um texto válido (até 255 caracteres).")
        elif _nome_duplicado(opcao.categoria, novo_nome, ignorar_pk=opcao.pk):
            _msg(request, messages.ERROR, f"A opção '{novo_nome}' já existe nesta lista.")
        else:
            antigo, opcao.nome = opcao.nome, novo_nome
            opcao.save(update_fields=["nome"])
            registrar_log(request.user, LogSistema.ACTION_EDICAO, "Opção de Assessoramento",
                          f"Renomeou a opção '{antigo}' para '{novo_nome}'")
            _msg(request, messages.SUCCESS, "Opção atualizada. As respostas já enviadas não foram alteradas.")

    elif acao == "alternar":
        opcao.ativo = not opcao.ativo
        opcao.save(update_fields=["ativo"])
        _reordenar_opcoes_ativas_primeiro(opcao.categoria)
        registrar_log(request.user, LogSistema.ACTION_EDICAO, "Opção de Assessoramento",
                      f"{'Exibiu' if opcao.ativo else 'Ocultou'} a opção '{opcao.nome}'")

    elif acao in ("subir", "descer"):
        itens = list(
            OpcaoAssessoramento.objects.filter(categoria=opcao.categoria).order_by("ordem", "nome", "id")
        )
        i = next(idx for idx, o in enumerate(itens) if o.pk == opcao.pk)
        j = i - 1 if acao == "subir" else i + 1
        if 0 <= j < len(itens):
            itens[i], itens[j] = itens[j], itens[i]
        _reordenar_opcoes_ativas_primeiro(opcao.categoria, itens)

    elif acao == "excluir":
        nome = opcao.nome
        cat_opcao = opcao.categoria
        opcao.delete()
        _reordenar_opcoes_ativas_primeiro(cat_opcao)
        registrar_log(request.user, LogSistema.ACTION_EXCLUSAO, "Opção de Assessoramento",
                      f"Excluiu a opção '{nome}'")
        _msg(request, messages.SUCCESS, f"Opção '{nome}' excluída. As respostas já enviadas foram mantidas.")

    return _voltar()


@user_passes_test(e_administrador, login_url="login")
def baixar_planilha_assessoramento(request):
    """Baixa as respostas de Assessoramento de todo o ano em .xlsx, com abas mensais, gráficos e consolidado do ano."""
    hoje = timezone.localdate()
    ano_str = request.GET.get("ano") or request.GET.get("mes")
    if ano_str:
        try:
            ano = int(str(ano_str).split("-")[0])
        except (ValueError, AttributeError, IndexError):
            ano = hoje.year
    else:
        ano = hoje.year

    respostas = RespostaAssessoramento.objects.filter(
        data__year=ano
    ).order_by("data", "criado_em")

    conteudo = gerar_xlsx_assessoramento(respostas, ano=ano)

    nome_arquivo = f"assessoramento_gte_{ano}.xlsx"
    resposta = HttpResponse(
        conteudo,
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    resposta["Content-Disposition"] = f'attachment; filename="{nome_arquivo}"'

    registrar_log(
        request.user,
        LogSistema.ACTION_CRIACAO,
        "Assessoramento",
        f"Efetuou o download da planilha de Assessoramento do ano {ano}"
    )
    return resposta


@user_passes_test(e_administrador, login_url="login")
@require_POST
@transaction.atomic
def excluir_resposta_assessoramento(request, pk):
    """Exclui um registro de assessoramento no painel admin."""
    resposta = get_object_or_404(RespostaAssessoramento, pk=pk)
    unidade = resposta.unidade or "Sem Unidade"
    data_str = resposta.data.strftime("%d/%m/%Y")

    resposta.delete()

    registrar_log(
        request.user,
        LogSistema.ACTION_EXCLUSAO,
        "Assessoramento",
        f"Excluiu a resposta de assessoramento de '{unidade}' no dia {data_str}"
    )
    _msg(request, messages.SUCCESS, f"Registro de {unidade} ({data_str}) excluído com sucesso.")
    return _voltar()
import unicodedata
import re
from datetime import datetime, date
from collections import Counter

from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Q, Case, When, Value, IntegerField, Count, Prefetch
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from agenda.forms import TipoAtividadeForm
from agenda.models import Atividade, TipoAtividade, LogSistema
from agenda.utils import registrar_log, e_administrador
from funcionarios.models import Funcionario, Atribuicao


@login_required(login_url="login")
def atribuicoes_equipe(request):
    query = request.GET.get("q", "").strip()

    # Exclui a empresa Tecsystem e o funcionário "GTE" da listagem.
    # O Prefetch carrega as atribuições de TODOS os funcionários em 1 única consulta
    # (antes, cada funcionário disparava consultas próprias ao banco remoto).
    funcionarios_qs = (
        Funcionario.objects.filter(ativo=True)
        .exclude(cargo__icontains="Tecsystem")
        .exclude(nome__iexact="GTE")
        .prefetch_related(
            Prefetch("atribuicoes", queryset=Atribuicao.objects.order_by("nome"))
        )
    )

    if query:
        funcionarios_qs = funcionarios_qs.filter(
            Q(nome__icontains=query) |
            Q(cargo__icontains=query) |
            Q(atribuicoes__nome__icontains=query)
        ).distinct()

    funcionarios = list(funcionarios_qs)

    # Calcula a lista de nomes UMA vez por funcionário, usando o prefetch (sem ir ao banco)
    for f in funcionarios:
        f.atribuicoes_nomes = [a.nome for a in f.atribuicoes.all()]

    # Ordenação Global Unificada (menos texto primeiro)
    funcionarios.sort(key=lambda f: sum(len(tag) for tag in f.atribuicoes_nomes))

    contexto = {
        "funcionarios": funcionarios,
        "query": query,
        "pagina_atual": "atribuicoes",
        "e_admin": e_administrador(request.user),
    }

    if request.headers.get('HX-Request'):
        return render(request, "agenda/partials/lista_atribuicoes.html", contexto)

    return render(request, "agenda/atribuicoes.html", contexto)


@user_passes_test(e_administrador, login_url="login")
def editar_atribuicao(request, pk):
    funcionario = get_object_or_404(Funcionario, pk=pk)

    if request.method == "POST":
        atribuicoes_raw = request.POST.get("atribuicoes", "").split(",")
        cargo = request.POST.get("cargo", "").strip()

        funcionario.cargo = cargo
        
        novas_atribuicoes = []
        for tag in atribuicoes_raw:
            tag_limpa = tag.strip()
            if tag_limpa:
                obj, _ = Atribuicao.objects.get_or_create(nome=tag_limpa)
                if obj not in novas_atribuicoes:
                    novas_atribuicoes.append(obj)
        
        funcionario.atribuicoes.set(novas_atribuicoes)
        funcionario.save()

        registrar_log(
            request.user,
            LogSistema.ACTION_EDICAO,
            "Atribuições de Funcionário",
            f"Atualizou as atribuições/cargo de {funcionario.nome}"
        )
        return redirect("atribuicoes_equipe")

    todas_atribuicoes = Atribuicao.objects.values_list("nome", flat=True).order_by("nome")

    contexto = {
        "funcionario": funcionario,
        "atribuicoes_atuais_str": ", ".join(funcionario.lista_atribuicoes),
        "atribuicoes_sugeridas": list(todas_atribuicoes)
    }

    return render(request, "agenda/atribuicao_form.html", contexto)


@user_passes_test(e_administrador, login_url="login")
def gerenciar_atribuicoes(request):
    """View para o Administrador criar, editar e excluir tags globais de Atribuição"""
    if request.method == "POST":
        acao = request.POST.get("acao")
        
        if acao == "criar":
            nome = request.POST.get("nome", "").strip()
            if nome:
                Atribuicao.objects.get_or_create(nome=nome)
                messages.success(request, f"Atribuição '{nome}' criada com sucesso!")
                
        elif acao == "editar":
            atribuicao_id = request.POST.get("atribuicao_id")
            novo_nome = request.POST.get("novo_nome", "").strip()
            if atribuicao_id and novo_nome:
                atrib = get_object_or_404(Atribuicao, pk=atribuicao_id)
                nome_antigo = atrib.nome
                atrib.nome = novo_nome
                atrib.save()
                messages.success(request, f"Atribuição '{nome_antigo}' renomeada para '{novo_nome}' em todos os funcionários!")

        elif acao == "excluir":
            atribuicao_id = request.POST.get("atribuicao_id")
            if atribuicao_id:
                atrib = get_object_or_404(Atribuicao, pk=atribuicao_id)
                nome = atrib.nome
                atrib.delete()
                messages.success(request, f"Atribuição '{nome}' excluída do sistema.")

        return redirect(reverse('painel_admin') + '#atribuicoes')

    return redirect('painel_admin')


@user_passes_test(e_administrador, login_url="login")
def painel_admin(request):
    # Tudo é materializado em lista (list) para evitar consultas repetidas
    # durante a renderização do template (importante com banco remoto, como o Neon).
    logs = list(
        LogSistema.objects.select_related("usuario").order_by("-id")[:50]
    )

    # GTE sempre no topo (prioridade = 0); os demais em ordem alfabética
    funcionarios = list(
        Funcionario.objects.annotate(
            prioridade=Case(
                When(nome__iexact="GTE", then=Value(0)),
                default=Value(1),
                output_field=IntegerField(),
            )
        ).order_by("prioridade", "nome")
    )

    tipos_atividades = list(TipoAtividade.objects.order_by("nome"))

    # Contagem de funcionários por atribuição em UMA única consulta
    todas_atribuicoes = list(
        Atribuicao.objects.annotate(qtd_funcionarios=Count("funcionarios"))
        .order_by("nome")
    )

    contexto = {
        "logs": logs,
        "funcionarios": funcionarios,
        "tipos_atividades": tipos_atividades,
        "atribuicoes": todas_atribuicoes,
        "total_funcionarios": len(funcionarios),
        "total_atribuicoes": len(todas_atribuicoes),
        "pagina_atual": "painel_admin",
    }
    return render(request, "agenda/painel/painel_admin.html", contexto)


@user_passes_test(e_administrador, login_url="login")
def adicionar_funcionario(request):
    if request.method == "POST":
        nome = request.POST.get("nome", "").strip()
        cargo = request.POST.get("cargo", "").strip()
        turno = request.POST.get("turno", Funcionario.TURNO_INTEGRAL)
        atribuicoes_raw = request.POST.get("atribuicoes", "").strip()
        dia_aniv = request.POST.get("dia_aniversario")
        mes_aniv = request.POST.get("mes_aniversario")
        is_admin = request.POST.get("is_admin") == "on"

        func = Funcionario.objects.create(
            nome=nome,
            cargo=cargo,
            turno=turno,
            dia_aniversario=int(dia_aniv) if dia_aniv else None,
            mes_aniversario=int(mes_aniv) if mes_aniv else None,
        )

        if atribuicoes_raw:
            tags = [t.strip() for t in atribuicoes_raw.split(",") if t.strip()]
            objs = [Atribuicao.objects.get_or_create(nome=t)[0] for t in tags]
            func.atribuicoes.set(objs)

        if hasattr(func, 'user') and func.user:
            func.user.is_staff = is_admin
            func.user.is_superuser = is_admin
            func.user.save()

        registrar_log(
            request.user,
            LogSistema.ACTION_CRIACAO,
            "Funcionário",
            f"Cadastrou o funcionário '{func.nome}' ({func.cargo})"
        )
        return redirect(reverse('painel_admin') + '#funcionarios')

    return render(request, "agenda/painel/funcionario_form.html", {"titulo": "Cadastrar Funcionário"})


@user_passes_test(e_administrador, login_url="login")
def editar_funcionario(request, pk):
    funcionario = get_object_or_404(Funcionario, pk=pk)

    if request.method == "POST":
        funcionario.nome = request.POST.get("nome", "").strip()
        funcionario.cargo = request.POST.get("cargo", "").strip()
        funcionario.turno = request.POST.get("turno", Funcionario.TURNO_INTEGRAL)

        dia_aniv = request.POST.get("dia_aniversario")
        mes_aniv = request.POST.get("mes_aniversario")
        funcionario.dia_aniversario = int(dia_aniv) if dia_aniv else None
        funcionario.mes_aniversario = int(mes_aniv) if mes_aniv else None
        funcionario.ativo = request.POST.get("ativo") == "on"

        is_admin = request.POST.get("is_admin") == "on"

        funcionario.save()

        if hasattr(funcionario, 'user') and funcionario.user:
            funcionario.user.is_staff = is_admin
            funcionario.user.is_superuser = is_admin
            funcionario.user.save()

        registrar_log(
            request.user,
            LogSistema.ACTION_EDICAO,
            "Funcionário",
            f"Editou o cadastro do funcionário '{funcionario.nome}' (Admin: {is_admin})"
        )
        return redirect(reverse('painel_admin') + '#funcionarios')

    return render(request, "agenda/painel/funcionario_form.html", {"funcionario": funcionario, "titulo": "Editar Funcionário"})


@user_passes_test(e_administrador, login_url="login")
def excluir_funcionario(request, pk):
    funcionario = get_object_or_404(Funcionario, pk=pk)
    if request.method == "POST":
        nome = funcionario.nome
        funcionario.delete()
        registrar_log(
            request.user,
            LogSistema.ACTION_EXCLUSAO,
            "Funcionário",
            f"Excluiu o funcionário '{nome}' do sistema"
        )
        return redirect(reverse('painel_admin') + '#funcionarios')

    return render(request, "agenda/painel/funcionario_confirmar_exclusao.html", {"funcionario": funcionario})


@user_passes_test(e_administrador, login_url="login")
def adicionar_tipo_atividade(request):
    if request.method == 'POST':
        form = TipoAtividadeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tipo de atividade adicionado com sucesso!')
            return redirect(reverse('painel_admin') + '#tipos')
    else:
        form = TipoAtividadeForm()
    
    context = {
        'form': form,
        'titulo': 'Novo Tipo de Atividade'
    }
    return render(request, 'agenda/painel/form_tipo_atividade.html', context)


@user_passes_test(e_administrador, login_url="login")
def editar_tipo_atividade(request, pk):
    tipo = get_object_or_404(TipoAtividade, pk=pk)
    
    if request.method == 'POST':
        form = TipoAtividadeForm(request.POST, instance=tipo)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tipo de atividade atualizado com sucesso!')
            return redirect(reverse('painel_admin') + '#tipos')
    else:
        form = TipoAtividadeForm(instance=tipo)
        
    context = {
        'form': form,
        'titulo': 'Editar Tipo de Atividade'
    }
    return render(request, 'agenda/painel/form_tipo_atividade.html', context)


@user_passes_test(e_administrador, login_url="login")
def excluir_tipo_atividade(request, pk):
    tipo = get_object_or_404(TipoAtividade, pk=pk)
    
    if request.method == 'POST':
        tipo.delete()
        messages.success(request, 'Tipo de atividade excluído com sucesso!')
        return redirect(reverse('painel_admin') + '#tipos')
        
    return render(request, 'agenda/painel/confirmar_exclusao.html', {'item': tipo.nome})


# ---------------------------------------------------------------
# Importação do Calendário Escolar via Texto Inteligente (IA)
# ---------------------------------------------------------------
@user_passes_test(e_administrador, login_url="login")
def importar_calendario_texto(request):
    if request.method == "POST":
        ano = request.POST.get("ano")
        texto_calendario = request.POST.get("texto_calendario", "").strip()
        
        if not ano or not texto_calendario:
            messages.error(request, "Preencha o ano e cole o texto gerado pela IA.")
            return redirect(reverse('painel_admin') + '#calendario')
            
        ano_letivo = int(ano)

        Atividade.objects.filter(
            funcionario__isnull=True,
            data_inicio__year=ano_letivo,
            tipo__nome__in=['Feriado', 'Férias/Recesso', 'Evento Escolar'],
        ).delete()

        tipos = {
            'feriado': TipoAtividade.objects.get_or_create(nome='Feriado')[0],
            'recesso': TipoAtividade.objects.get_or_create(nome='Férias/Recesso')[0],
            'evento escolar': TipoAtividade.objects.get_or_create(nome='Evento Escolar')[0],
        }

        contador_criados = 0
        linhas = texto_calendario.split('\n')

        for linha in linhas:
            linha = linha.strip()
            if not linha or '|' not in linha:
                continue
                
            partes = [p.strip() for p in linha.split('|')]
            
            try:
                if len(partes) == 3:
                    dt_ini_str, tipo_str, descricao = partes
                    dt_fim_str = None
                elif len(partes) == 4:
                    dt_ini_str, dt_fim_str, tipo_str, descricao = partes
                else:
                    continue

                data_inicio = datetime.strptime(dt_ini_str, '%Y-%m-%d').date()
                data_fim = datetime.strptime(dt_fim_str, '%Y-%m-%d').date() if dt_fim_str else None
                
                tipo_obj = tipos.get(tipo_str.lower())
                if not tipo_obj:
                    tipo_obj = tipos['feriado']

                _, criado = Atividade.objects.get_or_create(
                    funcionario=None,
                    data_inicio=data_inicio,
                    tipo=tipo_obj,
                    descricao=descricao,
                    defaults={'data_fim': data_fim},
                )
                if criado:
                    contador_criados += 1
            except Exception as e:
                print(f"Erro ao processar linha '{linha}': {e}")
                continue

        registrar_log(
            request.user,
            LogSistema.ACTION_CRIACAO,
            "Calendário Escolar",
            f"Importou via texto o calendário de {ano} ({contador_criados} registos gerados)"
        )
        
        if contador_criados == 0:
            messages.warning(request, "Nenhum evento válido foi reconhecido no texto fornecido.")
        else:
            messages.success(request, f"Calendário importado com sucesso! {contador_criados} eventos gerados na agenda.")
            
        return redirect(reverse('painel_admin') + '#calendario')
            
    return redirect('painel_admin')
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from agenda.forms import TipoAtividadeForm
from agenda.models import LogSistema, TipoAtividade
from agenda.utils import registrar_log, e_administrador
from funcionarios.models import Funcionario


@login_required(login_url="login")
def atribuicoes_equipe(request):
    query = request.GET.get("q", "").strip()

    funcionarios = Funcionario.objects.filter(ativo=True).exclude(
        cargo__icontains="Tecsystem"
    )

    if query:
        funcionarios = funcionarios.filter(
            Q(nome__icontains=query) |
            Q(cargo__icontains=query) |
            Q(atribuicoes__icontains=query)
        )

    funcionarios = funcionarios.order_by("nome")

    contexto = {
        "funcionarios": funcionarios,
        "query": query,
        "pagina_atual": "atribuicoes",
        "e_admin": e_administrador(request.user),
    }

    if request.htmx:
        return render(request, "agenda/partials/lista_atribuicoes.html", contexto)

    return render(request, "agenda/atribuicoes.html", contexto)


@user_passes_test(e_administrador, login_url="login")
def editar_atribuicao(request, pk):
    funcionario = get_object_or_404(Funcionario, pk=pk)

    if request.method == "POST":
        atribuicoes = request.POST.get("atribuicoes", "").strip()
        cargo = request.POST.get("cargo", "").strip()

        funcionario.atribuicoes = atribuicoes
        funcionario.cargo = cargo
        funcionario.save()

        registrar_log(
            request.user,
            LogSistema.ACTION_EDICAO,
            "Atribuições de Funcionário",
            f"Atualizou as atribuições/cargo do funcionário {funcionario.nome}"
        )
        return redirect("atribuicoes_equipe")

    todas_atribuicoes = set()
    for f in Funcionario.objects.filter(ativo=True).exclude(atribuicoes=""):
        if f.atribuicoes:
            tags = [tag.strip() for tag in f.atribuicoes.split(",") if tag.strip()]
            todas_atribuicoes.update(tags)

    contexto = {
        "funcionario": funcionario,
        "atribuicoes_sugeridas": sorted(list(todas_atribuicoes))
    }

    return render(request, "agenda/atribuicao_form.html", contexto)


@user_passes_test(e_administrador, login_url="login")
def painel_admin(request):
    logs = LogSistema.objects.select_related("usuario").all()[:100]
    funcionarios = Funcionario.objects.all().order_by("nome")
    tipos_atividades = TipoAtividade.objects.all().order_by("nome")

    contexto = {
        "logs": logs,
        "funcionarios": funcionarios,
        "tipos_atividades": tipos_atividades,
        "total_logs": LogSistema.objects.count(),
        "total_funcionarios": funcionarios.count(),
        "pagina_atual": "painel_admin",
    }
    return render(request, "agenda/painel/painel_admin.html", contexto)


@user_passes_test(e_administrador, login_url="login")
def adicionar_funcionario(request):
    if request.method == "POST":
        nome = request.POST.get("nome", "").strip()
        cargo = request.POST.get("cargo", "").strip()
        turno = request.POST.get("turno", Funcionario.TURNO_INTEGRAL)
        atribuicoes = request.POST.get("atribuicoes", "").strip()
        dia_aniv = request.POST.get("dia_aniversario")
        mes_aniv = request.POST.get("mes_aniversario")
        is_admin = request.POST.get("is_admin") == "on"

        func = Funcionario.objects.create(
            nome=nome,
            cargo=cargo,
            turno=turno,
            atribuicoes=atribuicoes,
            dia_aniversario=int(dia_aniv) if dia_aniv else None,
            mes_aniversario=int(mes_aniv) if mes_aniv else None,
        )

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
        funcionario.atribuicoes = request.POST.get("atribuicoes", "").strip()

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
# Contexto do Projeto Django para Otimização

## Estrutura de Diretórios
```text
├── .dockerignore
├── .env
├── .gitignore
├── escolas.txt
├── manage.py
├── Procfile
├── projeto_para_claude.md
├── README.md
├── requirements.txt
├── teste.py
├── agenda/
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── relatorios.py
│   ├── tests.py
│   ├── urls.py
│   ├── utils.py
│   ├── __init__.py
│   ├── migrations/
│   │   ├── 0001_initial.py
│   │   ├── 0002_alter_atividade_options_and_more.py
│   │   ├── 0003_alter_atividade_data_fim_alter_atividade_data_inicio.py
│   │   ├── 0004_calendarioescolarupload.py
│   │   ├── 0005_alter_atividade_funcionario.py
│   │   ├── 0006_tipoatividade_cor_texto_alter_tipoatividade_cor.py
│   │   ├── 0007_reservasala.py
│   │   ├── 0008_alter_reservasala_solicitante.py
│   │   ├── __init__.py
│   ├── views/
│   │   ├── admin_views.py
│   │   ├── agenda_views.py
│   │   ├── atividade_views.py
│   │   ├── auth_views.py
│   │   ├── reuniao_views.py
│   │   ├── __init__.py
├── config/
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   ├── __init__.py
├── funcionarios/
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── signals.py
│   ├── tests.py
│   ├── views.py
│   ├── __init__.py
│   ├── migrations/
│   │   ├── 0001_initial.py
│   │   ├── 0002_funcionario_data_nascimento_funcionario_turno_and_more.py
│   │   ├── 0003_remove_funcionario_data_nascimento_and_more.py
│   │   ├── 0004_funcionario_user.py
│   │   ├── 0005_funcionario_atribuicoes.py
│   │   ├── 0006_alter_funcionario_atribuicoes.py
│   │   ├── 0007_atribuicao_remove_funcionario_atribuicoes_and_more.py
│   │   ├── __init__.py
├── static/
│   ├── img/
├── templates/
│   ├── agenda/
│   │   ├── agenda_dia.html
│   │   ├── atividade_confirmar_exclusao.html
│   │   ├── atividade_form.html
│   │   ├── atribuicao_form.html
│   │   ├── atribuicoes.html
│   │   ├── base.html
│   │   ├── calendario_mes.html
│   │   ├── dashboard.html
│   │   ├── observacao_form.html
│   │   ├── sala_reuniao.html
│   │   ├── auth/
│   │   │   ├── login.html
│   │   ├── painel/
│   │   │   ├── confirmar_exclusao.html
│   │   │   ├── form_tipo_atividade.html
│   │   │   ├── funcionario_confirmar_exclusao.html
│   │   │   ├── funcionario_form.html
│   │   │   ├── painel_admin.html
│   │   │   ├── revisar_calendario.html
│   │   ├── partials/
│   │   │   ├── lista_atribuicoes.html
```

## Código Fonte dos Arquivos Principais

### Arquivo: `agenda\forms.py`
```python
from pathlib import Path
from django import forms
from django.conf import settings
from django.db.models import Case, When, Value, IntegerField
from .models import Atividade, TipoAtividade
from funcionarios.models import Funcionario


class TipoAtividadeForm(forms.ModelForm):
    class Meta:
        model = TipoAtividade
        fields = ['nome', 'cor', 'cor_texto']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Reunião, Abono'}),
            'cor': forms.TextInput(attrs={'class': 'form-control form-control-color', 'type': 'color'}),
            'cor_texto': forms.TextInput(attrs={'class': 'form-control form-control-color', 'type': 'color'}),
        }


def carregar_escolas():
    """Lê o arquivo escolas.txt na raiz do projeto e retorna a lista de opções."""
    caminho_txt = Path(settings.BASE_DIR) / "escolas.txt"
    choices = [("", "- Selecione a escola ou local -")]

    if caminho_txt.exists():
        with open(caminho_txt, "r", encoding="utf-8") as file:
            escolas = [line.strip() for line in file if line.strip()]
            for escola in escolas:
                choices.append((escola, escola))
    return choices


class AtividadeForm(forms.ModelForm):
    local = forms.ChoiceField(
        choices=[],
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
        label="Local / Escola"
    )

    class Meta:
        model = Atividade
        fields = ["funcionario", "tipo", "data_inicio", "data_fim", "local", "descricao"]
        widgets = {
            "funcionario": forms.Select(attrs={"class": "form-select"}),
            "tipo": forms.Select(attrs={"class": "form-select"}),
            "data_inicio": forms.DateInput(
                format="%Y-%m-%d",
                attrs={"type": "date", "class": "form-control"}
            ),
            "data_fim": forms.DateInput(
                format="%Y-%m-%d",
                attrs={"type": "date", "class": "form-control"}
            ),
            "descricao": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Exclui Tecsystem e coloca 'GTE' com prioridade de ordenação (0), seguido dos demais por ordem alfabética (1)
        self.fields["funcionario"].queryset = Funcionario.objects.filter(
            ativo=True
        ).exclude(cargo__icontains="Tecsystem").annotate(
            prioridade=Case(
                When(nome__iexact="GTE", then=Value(0)),
                default=Value(1),
                output_field=IntegerField(),
            )
        ).order_by("prioridade", "nome")

        # Deixa a data de fim opcional
        self.fields["data_fim"].required = False

        # Carrega a lista de escolas dinâmica a partir do escolas.txt
        self.fields["local"].choices = carregar_escolas()
```

### Arquivo: `agenda\models.py`
```python
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from funcionarios.models import Funcionario


class TipoAtividade(models.Model):
    nome = models.CharField(max_length=50, unique=True, verbose_name="Nome do Tipo")
    cor = models.CharField(
        max_length=7,
        default="#eff6ff",
        verbose_name="Cor de Fundo (Hexadecimal)",
        help_text="Ex: #eff6ff ou #fef9c3"
    )
    cor_texto = models.CharField(
        max_length=7,
        default="#111827",
        verbose_name="Cor do Texto (Hexadecimal)",
        help_text="Ex: #111827 (Preto/Escuro) ou #ffffff (Branco)"
    )

    class Meta:
        ordering = ["nome"]
        verbose_name = "Tipo de Atividade"
        verbose_name_plural = "Tipos de Atividades"

    def __str__(self):
        return self.nome


class Atividade(models.Model):
    funcionario = models.ForeignKey(
        Funcionario,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="atividades",
        verbose_name="Funcionário",
        help_text="Deixe em branco se for um feriado ou evento global do sistema."
    )
    tipo = models.ForeignKey(
        TipoAtividade,
        on_delete=models.PROTECT,
        related_name="atividades",
        verbose_name="Tipo de Atividade"
    )
    data_inicio = models.DateField(db_index=True, verbose_name="Data de Início")
    data_fim = models.DateField(
        db_index=True,
        blank=True,
        null=True,
        verbose_name="Data de Fim",
        help_text="Deixe em branco se for atividade de apenas um dia."
    )
    local = models.CharField(max_length=150, blank=True, null=True, verbose_name="Local / Escola")
    descricao = models.TextField(blank=True, null=True, verbose_name="Descrição")
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-data_inicio", "funcionario__nome"]
        verbose_name = "Atividade"
        verbose_name_plural = "Atividades"

    def __str__(self):
        if self.funcionario:
            return f"{self.funcionario.nome} - {self.tipo.nome} ({self.data_inicio:%d/%m/%Y})"
        return f"[Global] {self.tipo.nome}: {self.descricao or 'Feriado/Evento'} ({self.data_inicio:%d/%m/%Y})"

    def clean(self):
        super().clean()
        if self.data_inicio and self.data_fim and self.data_fim < self.data_inicio:
            raise ValidationError(
                {"data_fim": "A data de fim não pode ser anterior à data de início."}
            )


class ObservacaoGeral(models.Model):
    data = models.DateField(unique=True, verbose_name="Data")
    texto = models.TextField(verbose_name="Observação")
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-data"]
        verbose_name = "Observação Geral"
        verbose_name_plural = "Observações Gerais"

    def __str__(self):
        return f"Observação de {self.data:%d/%m/%Y}"


class LogSistema(models.Model):
    ACTION_CRIACAO = "CRIACAO"
    ACTION_EDICAO = "EDICAO"
    ACTION_EXCLUSAO = "EXCLUSAO"
    ACTION_AUTH = "AUTH"

    ACTION_CHOICES = [
        (ACTION_CRIACAO, "Criação"),
        (ACTION_EDICAO, "Edição"),
        (ACTION_EXCLUSAO, "Exclusão"),
        (ACTION_AUTH, "Autenticação"),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Usuário"
    )
    acao = models.CharField(max_length=20, choices=ACTION_CHOICES, verbose_name="Ação")
    modelo = models.CharField(max_length=50, verbose_name="Item Modificado")
    descricao = models.TextField(verbose_name="Descrição da Alteração")
    data_hora = models.DateTimeField(auto_now_add=True, verbose_name="Data/Hora")

    class Meta:
        ordering = ["-data_hora"]
        verbose_name = "Log do Sistema"
        verbose_name_plural = "Logs do Sistema"

    def __str__(self):
        user_str = self.usuario.username if self.usuario else "Sistema"
        return f"[{self.data_hora:%d/%m/%Y %H:%M}] {user_str} - {self.get_acao_display()}: {self.descricao}"


class CalendarioEscolarUpload(models.Model):
    ano = models.IntegerField(unique=True, verbose_name="Ano Letivo")
    arquivo_pdf = models.FileField(upload_to="calendarios/", verbose_name="Arquivo PDF do Calendário")
    enviado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Calendário Escolar {self.ano}"


class ReservaSala(models.Model):
    solicitante = models.CharField(
        max_length=150, 
        verbose_name="Solicitante / Setor"
    )
    titulo = models.CharField(max_length=150, verbose_name="Título / Assunto da Reunião")
    data = models.DateField(db_index=True, verbose_name="Data")
    hora_inicio = models.TimeField(verbose_name="Hora de Início")
    hora_fim = models.TimeField(verbose_name="Hora de Término")
    observacao = models.TextField(blank=True, null=True, verbose_name="Observações")
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["data", "hora_inicio"]
        verbose_name = "Reserva de Sala de Reunião"
        verbose_name_plural = "Reservas de Sala de Reunião"

    def __str__(self):
        return f"{self.titulo} ({self.solicitante}) - {self.data:%d/%m/%Y}"
```

### Arquivo: `agenda\urls.py`
```python
from django.urls import path
from django.views.generic import RedirectView
from . import views
from .views import agenda_views, reuniao_views
from .views.admin_views import (
    atribuicoes_equipe,
    editar_atribuicao,
    painel_admin,
    adicionar_funcionario,
    editar_funcionario,
    excluir_funcionario,
    adicionar_tipo_atividade,
    editar_tipo_atividade,
    excluir_tipo_atividade,
    importar_calendario_texto,
    gerenciar_atribuicoes,
    gerar_relatorio_excel,
    exportar_backup_json,
)

urlpatterns = [
    # Autenticação
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),

    # Rota Principal "/" abre o Calendário
    path("", views.calendario_mes, name="calendario_mes"),
    path("mes/", RedirectView.as_view(url="/", permanent=False)),
    
    # Demais visualizações
    path("dashboard/", views.dashboard, name="dashboard"),
    path("agenda-dia/", views.agenda_dia, name="agenda_dia"),
    path("relatorio-mes/", agenda_views.gerar_relatorio_mes, name="gerar_relatorio_mes"),

    # Sala de Reunião
    path("sala-reuniao/", reuniao_views.sala_reuniao, name="sala_reuniao"),
    path("sala-reuniao/salvar/", reuniao_views.salvar_reserva_sala, name="salvar_reserva_sala"),
    path("sala-reuniao/<int:pk>/excluir/", reuniao_views.excluir_reserva_sala, name="excluir_reserva_sala"),

    # Atribuições da Equipe
    path("atribuicoes/", atribuicoes_equipe, name="atribuicoes_equipe"),
    path("atribuicoes/<int:pk>/editar/", editar_atribuicao, name="editar_atribuicao"),
    path("painel/atribuicoes/gerenciar/", gerenciar_atribuicoes, name="gerenciar_atribuicoes"),

    # Painel do Administrador
    path("painel-admin/", painel_admin, name="painel_admin"),
    path("painel-admin/relatorio/", gerar_relatorio_excel, name="gerar_relatorio_excel"),
    path("painel-admin/backup-json/", exportar_backup_json, name="exportar_backup_json"),
    path("painel-admin/funcionario/adicionar/", adicionar_funcionario, name="adicionar_funcionario"),
    path("painel-admin/funcionario/<int:pk>/editar/", editar_funcionario, name="editar_funcionario"),
    path("painel-admin/funcionario/<int:pk>/excluir/", excluir_funcionario, name="excluir_funcionario"),

    # Tipos de Atividade
    path("painel-admin/tipo-atividade/adicionar/", adicionar_tipo_atividade, name="adicionar_tipo_atividade"),
    path("painel-admin/tipo-atividade/<int:pk>/editar/", editar_tipo_atividade, name="editar_tipo_atividade"),
    path("painel-admin/tipo-atividade/<int:pk>/excluir/", excluir_tipo_atividade, name="excluir_tipo_atividade"),
    
    # Atividades e Observações
    path("atividade/adicionar/", views.adicionar_atividade, name="adicionar_atividade"),
    path("atividade/<int:pk>/editar/", views.editar_atividade, name="editar_atividade"),
    path("atividade/<int:pk>/excluir/", views.excluir_atividade, name="excluir_atividade"),
    path("observacao/<str:data>/", views.editar_observacao, name="editar_observacao"),

    # Importação do Calendário Escolar via Texto Inteligente (IA)
    path("admin-painel/importar-calendario-texto/", importar_calendario_texto, name="importar_calendario_texto"),
]
```

### Arquivo: `agenda\views\admin_views.py`
```python
import logging
from io import StringIO
from datetime import date, datetime, timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.management import call_command
from django.db import transaction
from django.db.models import Q, Case, When, Value, IntegerField, Count, Prefetch
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.urls import reverse

from agenda.forms import TipoAtividadeForm
from agenda.models import Atividade, TipoAtividade, LogSistema
from agenda.relatorios import dias_uteis, gerar_xlsx
from agenda.utils import registrar_log, e_administrador
from funcionarios.models import Funcionario, Atribuicao

logger = logging.getLogger(__name__)


@user_passes_test(e_administrador, login_url="login")
def exportar_backup_json(request):
    """Gera um arquivo JSON contendo o backup completo de todas as tabelas do sistema."""
    out = StringIO()
    
    # Ao não especificar apps e usar exclude, ele exporta TODAS as tabelas do banco no Neon
    call_command(
        'dumpdata',
        exclude=['contenttypes', 'auth.permission'],
        stdout=out,
        indent=2,
        use_natural_foreign_keys=True,
        use_natural_primary_keys=True
    )

    data_formatada = timezone.localtime().strftime("%Y_%m_%d_%H%M")
    nome_arquivo = f"backup_completo_gte_{data_formatada}.json"

    resposta = HttpResponse(out.getvalue(), content_type="application/json; charset=utf-8")
    resposta["Content-Disposition"] = f'attachment; filename="{nome_arquivo}"'

    registrar_log(
        request.user,
        LogSistema.ACTION_CRIACAO,
        "Backup",
        "Efetuou o download do backup completo do banco de dados em JSON"
    )
    return resposta


@login_required(login_url="login")
def atribuicoes_equipe(request):
    query = request.GET.get("q", "").strip()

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

    for f in funcionarios:
        f.atribuicoes_nomes = [a.nome for a in f.atribuicoes.all()]

    funcionarios.sort(key=lambda f: sum(len(tag) for tag in f.atribuicoes_nomes))

    contexto = {
        "funcionarios": funcionarios,
        "query": query,
        "pagina_atual": "atribuicoes",
        "e_admin": e_administrador(request.user),
    }

    if request.headers.get("HX-Request"):
        return render(request, "agenda/partials/lista_atribuicoes.html", contexto)

    return render(request, "agenda/atribuicoes.html", contexto)


@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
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
@transaction.atomic
def gerenciar_atribuicoes(request):
    """View para o Administrador criar, editar e excluir tags globais de Atribuição"""
    if request.method == "POST":
        acao = request.POST.get("acao")
        
        if acao == "criar":
            nome = request.POST.get("nome", "").strip()
            if nome:
                atrib, criada = Atribuicao.objects.get_or_create(nome=nome)
                if criada:
                    registrar_log(request.user, LogSistema.ACTION_CRIACAO, "Atribuição Global", f"Criou a atribuição '{nome}'")
                    messages.success(request, f"Atribuição '{nome}' criada com sucesso!")
                
        elif acao == "editar":
            atribuicao_id = request.POST.get("atribuicao_id")
            novo_nome = request.POST.get("novo_nome", "").strip()
            if atribuicao_id and novo_nome:
                atrib = get_object_or_404(Atribuicao, pk=atribuicao_id)
                nome_antigo = atrib.nome
                atrib.nome = novo_nome
                atrib.save()
                registrar_log(request.user, LogSistema.ACTION_EDICAO, "Atribuição Global", f"Renomeou atribuição '{nome_antigo}' para '{novo_nome}'")
                messages.success(request, f"Atribuição '{nome_antigo}' renomeada para '{novo_nome}' em todos os funcionários!")

        elif acao == "excluir":
            atribuicao_id = request.POST.get("atribuicao_id")
            if atribuicao_id:
                atrib = get_object_or_404(Atribuicao, pk=atribuicao_id)
                nome = atrib.nome
                atrib.delete()
                registrar_log(request.user, LogSistema.ACTION_EXCLUSAO, "Atribuição Global", f"Excluiu a atribuição '{nome}'")
                messages.success(request, f"Atribuição '{nome}' excluída do sistema.")

        return redirect(f"{reverse('painel_admin')}#atribuicoes")

    return redirect("painel_admin")


@user_passes_test(e_administrador, login_url="login")
def painel_admin(request):
    logs = list(
        LogSistema.objects.select_related("usuario").order_by("-id")[:50]
    )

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


ESCOPOS_RELATORIO = {
    "todos": "Servidores e eventos globais (feriados, recessos etc.)",
    "servidores": "Somente atividades dos servidores",
    "globais": "Somente eventos globais (feriados, recessos etc.)",
}


def _parse_data_iso(valor):
    try:
        return datetime.strptime(valor, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def _ids(request, campo):
    return [int(v) for v in request.GET.getlist(campo) if v.isdigit()]


@user_passes_test(e_administrador, login_url="login")
def gerar_relatorio_excel(request):
    """Gera um relatório .xlsx filtrado por período, tipo(s), servidor(es) e abrangência."""
    hoje = timezone.localdate()
    inicio = _parse_data_iso(request.GET.get("data_inicio")) or hoje.replace(day=1)
    fim = _parse_data_iso(request.GET.get("data_fim"))
    if not fim:
        prox = date(inicio.year + 1, 1, 1) if inicio.month == 12 else date(inicio.year, inicio.month + 1, 1)
        fim = prox - timedelta(days=1)

    if fim < inicio:
        messages.error(request, "A data final não pode ser anterior à data inicial.")
        return redirect("painel_admin")
    if (fim - inicio).days > 1830:
        messages.error(request, "O período máximo do relatório é de 5 anos.")
        return redirect("painel_admin")

    escopo = request.GET.get("escopo", "todos")
    if escopo not in ESCOPOS_RELATORIO:
        escopo = "todos"
    tipo_ids = _ids(request, "tipos")
    func_ids = _ids(request, "funcionarios")

    qs = (
        Atividade.objects.filter(
            Q(data_fim__isnull=True, data_inicio__range=(inicio, fim))
            | Q(data_fim__isnull=False, data_inicio__lte=fim, data_fim__gte=inicio)
        )
        .select_related("funcionario", "tipo")
        .order_by("data_inicio", "tipo__nome", "funcionario__nome")
    )

    if tipo_ids and len(set(tipo_ids)) >= TipoAtividade.objects.count():
        tipo_ids = []
    if func_ids and len(set(func_ids)) >= Funcionario.objects.count():
        func_ids = []

    if tipo_ids:
        qs = qs.filter(tipo_id__in=tipo_ids)
    if escopo == "servidores":
        qs = qs.filter(funcionario__isnull=False)
    elif escopo == "globais":
        qs = qs.filter(funcionario__isnull=True)
    if func_ids and escopo != "globais":
        filtro = Q(funcionario_id__in=func_ids)
        if escopo == "todos":
            filtro |= Q(funcionario__isnull=True)
        qs = qs.filter(filtro)

    linhas = []
    for a in qs:
        ini_ef = max(a.data_inicio, inicio)
        fim_ef = min(a.data_fim or a.data_inicio, fim)
        linhas.append({
            "ini": a.data_inicio,
            "fim": a.data_fim or a.data_inicio,
            "dias": (fim_ef - ini_ef).days + 1,
            "uteis": dias_uteis(ini_ef, fim_ef),
            "servidor": a.funcionario.nome if a.funcionario else None,
            "cargo": a.funcionario.cargo if a.funcionario else "",
            "tipo": a.tipo.nome,
            "cor": getattr(a.tipo, "cor", ""),
            "cor_texto": getattr(a.tipo, "cor_texto", ""),
            "local": a.local or "",
            "descricao": a.descricao or "",
        })

    nomes_tipos = list(TipoAtividade.objects.filter(pk__in=tipo_ids).order_by("nome").values_list("nome", flat=True))
    nomes_func = list(Funcionario.objects.filter(pk__in=func_ids).order_by("nome").values_list("nome", flat=True))
    usuario = request.user
    ctx = {
        "inicio": inicio,
        "fim": fim,
        "tipos_txt": ", ".join(nomes_tipos) if tipo_ids else "Todos",
        "servidores_txt": ", ".join(nomes_func) if func_ids else "Todos",
        "escopo_txt": ESCOPOS_RELATORIO[escopo],
        "gerado_em": timezone.localtime(),
        "gerado_por": usuario.get_full_name() or usuario.get_username(),
    }

    conteudo = gerar_xlsx(linhas, ctx)
    nome_arquivo = f"relatorio_agenda_gte_{inicio:%Y-%m-%d}_a_{fim:%Y-%m-%d}.xlsx"
    resposta = HttpResponse(
        conteudo,
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    resposta["Content-Disposition"] = f'attachment; filename="{nome_arquivo}"'
    return resposta


@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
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

        user_obj = getattr(func, "user", None)
        if user_obj:
            user_obj.is_staff = is_admin
            user_obj.is_superuser = is_admin
            user_obj.save()

        registrar_log(
            request.user,
            LogSistema.ACTION_CRIACAO,
            "Funcionário",
            f"Cadastrou o funcionário '{func.nome}' ({func.cargo})"
        )
        return redirect(f"{reverse('painel_admin')}#funcionarios")

    return render(request, "agenda/painel/funcionario_form.html", {"titulo": "Cadastrar Funcionário"})


@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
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

        user_obj = getattr(funcionario, "user", None)
        if user_obj:
            user_obj.is_staff = is_admin
            user_obj.is_superuser = is_admin
            user_obj.save()

        registrar_log(
            request.user,
            LogSistema.ACTION_EDICAO,
            "Funcionário",
            f"Editou o cadastro do funcionário '{funcionario.nome}' (Admin: {is_admin})"
        )
        return redirect(f"{reverse('painel_admin')}#funcionarios")

    return render(request, "agenda/painel/funcionario_form.html", {"funcionario": funcionario, "titulo": "Editar Funcionário"})


@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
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
        messages.success(request, f"Funcionário '{nome}' excluído com sucesso!")
        return redirect(f"{reverse('painel_admin')}#funcionarios")

    return render(request, "agenda/painel/funcionario_confirmar_exclusao.html", {"funcionario": funcionario})


@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
def adicionar_tipo_atividade(request):
    if request.method == "POST":
        form = TipoAtividadeForm(request.POST)
        if form.is_valid():
            tipo = form.save()
            registrar_log(request.user, LogSistema.ACTION_CRIACAO, "Tipo de Atividade", f"Criou o tipo '{tipo.nome}'")
            messages.success(request, "Tipo de atividade adicionado com sucesso!")
            return redirect(f"{reverse('painel_admin')}#tipos")
    else:
        form = TipoAtividadeForm()
    
    context = {
        "form": form,
        "titulo": "Novo Tipo de Atividade"
    }
    return render(request, "agenda/painel/form_tipo_atividade.html", context)


@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
def editar_tipo_atividade(request, pk):
    tipo = get_object_or_404(TipoAtividade, pk=pk)
    
    if request.method == "POST":
        form = TipoAtividadeForm(request.POST, instance=tipo)
        if form.is_valid():
            form.save()
            registrar_log(request.user, LogSistema.ACTION_EDICAO, "Tipo de Atividade", f"Atualizou o tipo '{tipo.nome}'")
            messages.success(request, "Tipo de atividade atualizado com sucesso!")
            return redirect(f"{reverse('painel_admin')}#tipos")
    else:
        form = TipoAtividadeForm(instance=tipo)
        
    context = {
        "form": form,
        "titulo": "Editar Tipo de Atividade"
    }
    return render(request, "agenda/painel/form_tipo_atividade.html", context)


@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
def excluir_tipo_atividade(request, pk):
    tipo = get_object_or_404(TipoAtividade, pk=pk)
    
    if request.method == "POST":
        nome = tipo.nome
        tipo.delete()
        registrar_log(request.user, LogSistema.ACTION_EXCLUSAO, "Tipo de Atividade", f"Excluiu o tipo '{nome}'")
        messages.success(request, "Tipo de atividade excluído com sucesso!")
        return redirect(f"{reverse('painel_admin')}#tipos")
        
    return render(request, "agenda/painel/confirmar_exclusao.html", {"item": tipo.nome})


@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
def importar_calendario_texto(request):
    if request.method == "POST":
        ano = request.POST.get("ano")
        texto_calendario = request.POST.get("texto_calendario", "").strip()
        
        if not ano or not texto_calendario:
            messages.error(request, "Preencha o ano e cole o texto gerado pela IA.")
            return redirect(f"{reverse('painel_admin')}#calendario")
            
        try:
            ano_letivo = int(ano)
        except ValueError:
            messages.error(request, "O ano fornecido é inválido.")
            return redirect(f"{reverse('painel_admin')}#calendario")

        Atividade.objects.filter(
            funcionario__isnull=True,
            data_inicio__year=ano_letivo,
            tipo__nome__in=["Feriado", "Férias/Recesso", "Evento Escolar"],
        ).delete()

        tipos = {
            "feriado": TipoAtividade.objects.get_or_create(nome="Feriado")[0],
            "recesso": TipoAtividade.objects.get_or_create(nome="Férias/Recesso")[0],
            "evento escolar": TipoAtividade.objects.get_or_create(nome="Evento Escolar")[0],
        }

        contador_criados = 0
        linhas = texto_calendario.split("\n")

        for linha in linhas:
            linha = linha.strip()
            if not linha or "|" not in linha:
                continue
                
            partes = [p.strip() for p in linha.split("|")]
            
            try:
                if len(partes) == 3:
                    dt_ini_str, tipo_str, descricao = partes
                    dt_fim_str = None
                elif len(partes) == 4:
                    dt_ini_str, dt_fim_str, tipo_str, descricao = partes
                else:
                    continue

                data_inicio = datetime.strptime(dt_ini_str, "%Y-%m-%d").date()
                data_fim = datetime.strptime(dt_fim_str, "%Y-%m-%d").date() if dt_fim_str else None
                
                tipo_obj = tipos.get(tipo_str.lower(), tipos["feriado"])

                _, criado = Atividade.objects.get_or_create(
                    funcionario=None,
                    data_inicio=data_inicio,
                    tipo=tipo_obj,
                    descricao=descricao,
                    defaults={"data_fim": data_fim},
                )
                if criado:
                    contador_criados += 1
            except Exception as exc:
                logger.error("Erro ao processar linha do calendário '%s': %s", linha, exc)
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
            
        return redirect(f"{reverse('painel_admin')}#calendario")
            
    return redirect("painel_admin")
```

### Arquivo: `agenda\views\agenda_views.py`
```python
import csv
from datetime import date, timedelta
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Case, When, Value, IntegerField
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone

from agenda.models import Atividade, ObservacaoGeral
from funcionarios.models import Funcionario

# Função auxiliar para identificar tipos de afastamentos/lembretes
def e_evento_especial(nome_tipo):
    nome = nome_tipo.lower()
    return any(k in nome for k in ["abono", "férias", "ferias", "tre"])


@login_required(login_url="login")
def agenda_dia(request):
    data_str = request.GET.get("data")
    if data_str:
        try:
            data = date.fromisoformat(data_str)
        except ValueError:
            data = timezone.localdate()
    else:
        data = timezone.localdate()

    atividades_todas = (
        Atividade.objects.filter(
            Q(data_inicio=data, data_fim__isnull=True) |
            Q(data_inicio__lte=data, data_fim__gte=data)
        )
        .select_related("funcionario", "tipo")
        .annotate(
            ordem_exibicao=Case(
                When(funcionario__isnull=True, then=Value(1)),
                When(tipo__nome__icontains='Abono', then=Value(3)),
                When(tipo__nome__icontains='Férias', then=Value(4)),
                When(tipo__nome__icontains='Ferias', then=Value(4)),
                When(tipo__nome__icontains='TRE', then=Value(5)),
                default=Value(2),
                output_field=IntegerField(),
            )
        )
        .order_by("ordem_exibicao", "tipo__nome", "funcionario__nome")
    )

    atividades = []
    eventos_especiais = []
    
    for a in atividades_todas:
        if e_evento_especial(a.tipo.nome):
            eventos_especiais.append(a)
        else:
            atividades.append(a)

    observacao = ObservacaoGeral.objects.filter(data=data).first()
    aniversariantes = Funcionario.objects.filter(
        ativo=True,
        dia_aniversario=data.day,
        mes_aniversario=data.month
    )

    contexto = {
        "data": data,
        "atividades": atividades,
        "eventos_especiais": eventos_especiais,
        "observacao": observacao,
        "aniversariantes": aniversariantes,
        "dia_anterior": data - timedelta(days=1),
        "dia_seguinte": data + timedelta(days=1),
        "pagina_atual": "agenda",
    }
    return render(request, "agenda/agenda_dia.html", contexto)


@login_required(login_url="login")
def calendario_mes(request):
    hoje = timezone.localdate()
    mes_str = request.GET.get("mes")

    if mes_str:
        try:
            ano, mes = map(int, mes_str.split("-"))
            data_mes = date(ano, mes, 1)
        except (ValueError, TypeError):
            data_mes = hoje.replace(day=1)
    else:
        data_mes = hoje.replace(day=1)

    primeiro_dia = data_mes
    proximo_mes = date(data_mes.year + 1, 1, 1) if data_mes.month == 12 else date(data_mes.year, data_mes.month + 1, 1)
    ultimo_dia = proximo_mes - timedelta(days=1)

    atividades = (
        Atividade.objects.filter(
            Q(data_inicio__range=(primeiro_dia, ultimo_dia), data_fim__isnull=True) |
            Q(data_inicio__lte=ultimo_dia, data_fim__gte=primeiro_dia)
        )
        .select_related("funcionario", "tipo")
        .annotate(
            ordem_exibicao=Case(
                When(funcionario__isnull=True, then=Value(1)),
                When(tipo__nome__icontains='Abono', then=Value(3)),
                When(tipo__nome__icontains='Férias', then=Value(4)),
                When(tipo__nome__icontains='Ferias', then=Value(4)),
                When(tipo__nome__icontains='TRE', then=Value(5)),
                default=Value(2),
                output_field=IntegerField(),
            )
        )
        .order_by("ordem_exibicao", "tipo__nome", "funcionario__nome")
    )

    aniversariantes_mes = Funcionario.objects.filter(
        ativo=True,
        mes_aniversario=data_mes.month
    )

    aniversariantes_por_dia = {}
    for f in aniversariantes_mes:
        if f.dia_aniversario:
            aniversariantes_por_dia.setdefault(f.dia_aniversario, []).append(f)

    atividades_por_dia = {}
    for atividade in atividades:
        inicio = max(atividade.data_inicio, primeiro_dia)
        fim = min(atividade.data_fim or atividade.data_inicio, ultimo_dia)
        dia = inicio
        while dia <= fim:
            atividades_por_dia.setdefault(dia, []).append(atividade)
            dia += timedelta(days=1)

    for dia in atividades_por_dia:
        atividades_por_dia[dia].sort(
            key=lambda a: (
                a.ordem_exibicao,
                a.tipo.nome,
                a.funcionario.nome if a.funcionario else ''
            )
        )

    primeiro_dia_semana = (primeiro_dia.weekday() + 1) % 7
    dias = []

    for numero in range(1, ultimo_dia.day + 1):
        data_atual = date(data_mes.year, data_mes.month, numero)
        dias.append({
            "numero": numero,
            "data": data_atual,
            "atividades": atividades_por_dia.get(data_atual, []),
            "aniversariantes": aniversariantes_por_dia.get(numero, []),
        })

    espacos_inicio = [None] * primeiro_dia_semana
    total_celulas = len(espacos_inicio) + len(dias)
    espacos_fim = (7 - (total_celulas % 7)) % 7

    calendario = espacos_inicio + dias + [None] * espacos_fim
    semanas = [calendario[i:i + 7] for i in range(0, len(calendario), 7)]

    contexto = {
        "data_mes": data_mes,
        "semanas": semanas,
        "mes_anterior": date(data_mes.year - 1, 12, 1) if data_mes.month == 1 else date(data_mes.year, data_mes.month - 1, 1),
        "mes_seguinte": date(data_mes.year + 1, 1, 1) if data_mes.month == 12 else date(data_mes.year, data_mes.month + 1, 1),
        "pagina_atual": "calendario",
        "hoje": hoje,
    }
    return render(request, "agenda/calendario_mes.html", contexto)


@login_required(login_url="login")
def dashboard(request):
    hoje = timezone.localdate()
    hora_atual = timezone.localtime().hour

    atividades_hoje_todas = (
        Atividade.objects.filter(
            Q(data_inicio=hoje, data_fim__isnull=True) |
            Q(data_inicio__lte=hoje, data_fim__gte=hoje)
        )
        .select_related("funcionario", "tipo")
        .order_by("funcionario__nome")
    )

    atividades_hoje_lista = [
        a for a in atividades_hoje_todas
        if not e_evento_especial(a.tipo.nome)
    ]

    atividades_hoje_count = sum(
        1 for a in atividades_hoje_todas
        if a.funcionario_id is not None and not e_evento_especial(a.tipo.nome)
    )

    # Próximas atividades futuras (apenas tarefas atreladas a um funcionário específico)
    proximas_todas = (
        Atividade.objects.filter(
            data_inicio__gt=hoje,
            funcionario__isnull=False
        )
        .select_related("funcionario", "tipo")
        .order_by("data_inicio", "funcionario__nome")
    )

    proximas_atividades_lista = []
    lembretes = []

    for a in proximas_todas:
        if e_evento_especial(a.tipo.nome):
            lembretes.append(a)
        else:
            proximas_atividades_lista.append(a)

    proximas_atividades_count = len(proximas_atividades_lista)
    proximas_atividades_exibicao = proximas_atividades_lista[:5]

    observacao = ObservacaoGeral.objects.filter(data=hoje).first()

    # Exclui Tecsystem e o registro genérico 'GTE' da listagem de situação da equipe
    funcionarios_gte = Funcionario.objects.filter(ativo=True).exclude(
        cargo__icontains="Tecsystem"
    ).exclude(
        nome__iexact="GTE"
    ).order_by("nome")

    situacao_funcionarios = []

    for funcionario in funcionarios_gte:
        atividades_func = [a for a in atividades_hoje_todas if a.funcionario_id == funcionario.id]

        ausencia = next(
            (a for a in atividades_func if e_evento_especial(a.tipo.nome)),
            None
        )

        atividade_trabalho = next(
            (a for a in atividades_func if a != ausencia),
            None
        )

        if ausencia:
            situacao = "ausencia"
            texto_situacao = ausencia.tipo.nome
        elif funcionario.turno == Funcionario.TURNO_MATUTINO and hora_atual >= 12:
            situacao = "fora"
            texto_situacao = "Fora do expediente"
        elif funcionario.turno == Funcionario.TURNO_VESPERTINO and hora_atual < 12:
            situacao = "fora"
            texto_situacao = "Fora do expediente"
        elif atividade_trabalho:
            situacao = "ocupado"
            texto_situacao = "Ocupado"
        else:
            situacao = "livre"
            texto_situacao = "Livre"

        situacao_funcionarios.append({
            "funcionario": funcionario,
            "situacao": situacao,
            "texto_situacao": texto_situacao,
            "ocupado": bool(atividade_trabalho),
            "atividades": atividades_func,
        })

    ordem_prioridade = {"livre": 0, "ocupado": 1, "ausencia": 2, "fora": 3}
    situacao_funcionarios.sort(
        key=lambda item: (ordem_prioridade.get(item["situacao"], 4), item["funcionario"].nome)
    )

    contexto = {
        "hoje": hoje,
        "atividades_hoje": atividades_hoje_lista,
        "atividades_hoje_count": atividades_hoje_count,
        "proximas_atividades": proximas_atividades_exibicao,
        "proximas_atividades_count": proximas_atividades_count,
        "lembretes": lembretes[:10],
        "observacao": observacao,
        "situacao_funcionarios": situacao_funcionarios,
        "total_funcionarios": len(situacao_funcionarios),
        "pagina_atual": "dashboard",
    }

    return render(request, "agenda/dashboard.html", contexto)


@login_required(login_url="login")
def gerar_relatorio_mes(request):
    mes_str = request.GET.get("mes")
    hoje = timezone.localdate()

    if mes_str:
        try:
            ano, mes = map(int, mes_str.split("-"))
            data_mes = date(ano, mes, 1)
        except (ValueError, TypeError):
            data_mes = hoje.replace(day=1)
    else:
        data_mes = hoje.replace(day=1)

    primeiro_dia = data_mes
    proximo_mes = date(data_mes.year + 1, 1, 1) if data_mes.month == 12 else date(data_mes.year, data_mes.month + 1, 1)
    ultimo_dia = proximo_mes - timedelta(days=1)

    atividades = (
        Atividade.objects.filter(
            funcionario__isnull=False,
            data_inicio__lte=ultimo_dia
        )
        .filter(
            Q(data_fim__isnull=True, data_inicio__gte=primeiro_dia) |
            Q(data_fim__gte=primeiro_dia)
        )
        .exclude(tipo__nome__icontains="Abono")
        .exclude(tipo__nome__icontains="Férias")
        .exclude(tipo__nome__icontains="Ferias")
        .exclude(tipo__nome__icontains="TRE")
        .select_related("funcionario", "tipo")
        .order_by("data_inicio", "funcionario__nome")
    )

    nome_arquivo = f"relatorio_atividades_{data_mes.strftime('%Y_%m')}.csv"
    response = HttpResponse(content_type="text/csv; charset=utf-8-sig")
    response["Content-Disposition"] = f'attachment; filename="{nome_arquivo}"'

    writer = csv.writer(response, delimiter=";")
    writer.writerow(["Data Início", "Data Fim", "Funcionário", "Tipo de Atividade", "Local / Escola", "Descrição"])

    for a in atividades:
        writer.writerow([
            a.data_inicio.strftime("%d/%m/%Y"),
            a.data_fim.strftime("%d/%m/%Y") if a.data_fim else a.data_inicio.strftime("%d/%m/%Y"),
            a.funcionario.nome if a.funcionario else "",
            a.tipo.nome,
            a.local or "",
            a.descricao or ""
        ])

    return response
```

### Arquivo: `agenda\views\atividade_views.py`
```python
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
```

### Arquivo: `agenda\views\auth_views.py`
```python
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from agenda.models import LogSistema
from agenda.utils import registrar_log

def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        
        # O authenticate do Django percorre os backends definidos no settings.py
        # (LDAPBackend e ModelBackend) automaticamente.
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            if user.is_active:
                login(request, user)
                registrar_log(user, LogSistema.ACTION_AUTH, "Sessão", "Efetuou login no sistema")
                next_url = request.GET.get("next", "dashboard")
                if not url_has_allowed_host_and_scheme(
                    next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
                ) and next_url != "dashboard":
                    next_url = "dashboard"
                return redirect(next_url)
            else:
                messages.error(request, "Esta conta está desativada.")
        else:
            messages.error(request, "Usuário ou senha incorretos.")
    
    # Mantém o formulário limpo ou renderiza a página de login
    return render(request, "agenda/auth/login.html")


def logout_view(request):
    if request.user.is_authenticated:
        registrar_log(request.user, LogSistema.ACTION_AUTH, "Sessão", "Efetuou logout do sistema")
        logout(request)
    return redirect("login")
```

### Arquivo: `agenda\views\reuniao_views.py`
```python
from datetime import date, timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.dateparse import parse_date, parse_time

from agenda.models import ReservaSala, LogSistema
from agenda.utils import e_administrador, registrar_log


@login_required(login_url="login")
def sala_reuniao(request):
    hoje = timezone.localdate()
    mes_str = request.GET.get("mes")

    if mes_str:
        try:
            ano, mes = map(int, mes_str.split("-"))
            data_mes = date(ano, mes, 1)
        except (ValueError, TypeError):
            data_mes = hoje.replace(day=1)
    else:
        data_mes = hoje.replace(day=1)

    primeiro_dia = data_mes
    proximo_mes = date(data_mes.year + 1, 1, 1) if data_mes.month == 12 else date(data_mes.year, data_mes.month + 1, 1)
    ultimo_dia = proximo_mes - timedelta(days=1)

    reservas_mes = ReservaSala.objects.filter(
        data__range=(primeiro_dia, ultimo_dia)
    ).order_by("data", "hora_inicio")

    reservas_por_dia = {}
    for r in reservas_mes:
        reservas_por_dia.setdefault(r.data.day, []).append(r)

    primeiro_dia_semana = (primeiro_dia.weekday() + 1) % 7
    dias = []

    for numero in range(1, ultimo_dia.day + 1):
        data_atual = date(data_mes.year, data_mes.month, numero)
        dias.append({
            "numero": numero,
            "data": data_atual,
            "reservas": reservas_por_dia.get(numero, []),
        })

    espacos_inicio = [None] * primeiro_dia_semana
    total_celulas = len(espacos_inicio) + len(dias)
    espacos_fim = (7 - (total_celulas % 7)) % 7

    calendario = espacos_inicio + dias + [None] * espacos_fim
    semanas = [calendario[i:i + 7] for i in range(0, len(calendario), 7)]

    todas_reservas = ReservaSala.objects.all().order_by("-data", "-hora_inicio")

    contexto = {
        "data_mes": data_mes,
        "semanas": semanas,
        "mes_anterior": date(data_mes.year - 1, 12, 1) if data_mes.month == 1 else date(data_mes.year, data_mes.month - 1, 1),
        "mes_seguinte": date(data_mes.year + 1, 1, 1) if data_mes.month == 12 else date(data_mes.year, data_mes.month + 1, 1),
        "hoje": hoje,
        "todas_reservas": todas_reservas,
        "pagina_atual": "sala_reuniao",
        "e_admin": e_administrador(request.user),
    }

    return render(request, "agenda/sala_reuniao.html", contexto)


@login_required(login_url="login")
@transaction.atomic
def salvar_reserva_sala(request):
    if request.method == "POST":
        reserva_id = request.POST.get("reserva_id")
        solicitante = request.POST.get("solicitante", "").strip()
        titulo = request.POST.get("titulo", "").strip()
        data_str = request.POST.get("data")
        hora_inicio_str = request.POST.get("hora_inicio")
        hora_fim_str = request.POST.get("hora_fim")
        observacao = request.POST.get("observacao", "").strip()

        if not all([solicitante, titulo, data_str, hora_inicio_str, hora_fim_str]):
            messages.error(request, "Por favor, preencha todos os campos obrigatórios do agendamento.")
            return redirect("sala_reuniao")

        data_obj = parse_date(data_str)
        hora_inicio_obj = parse_time(hora_inicio_str)
        hora_fim_obj = parse_time(hora_fim_str)

        if not data_obj or not hora_inicio_obj or not hora_fim_obj:
            messages.error(request, "Formato de data ou hora inválido.")
            return redirect("sala_reuniao")

        if hora_inicio_obj >= hora_fim_obj:
            messages.error(request, "A hora de término deve ser posterior à hora de início.")
            return redirect("sala_reuniao")

        conflitos = ReservaSala.objects.filter(
            data=data_obj,
            hora_inicio__lt=hora_fim_obj,
            hora_fim__gt=hora_inicio_obj
        )

        if reserva_id:
            conflitos = conflitos.exclude(pk=reserva_id)

        if conflitos.exists():
            conflito_item = conflitos.first()
            messages.error(
                request,
                f"Conflito de Horário! A Sala de Reunião já está reservada no dia "
                f"{data_obj.strftime('%d/%m/%Y')} das {conflito_item.hora_inicio.strftime('%H:%M')} "
                f"às {conflito_item.hora_fim.strftime('%H:%M')} por '{conflito_item.titulo}' ({conflito_item.solicitante})."
            )
            return redirect("sala_reuniao")

        if reserva_id:
            reserva = get_object_or_404(ReservaSala, pk=reserva_id)
            reserva.solicitante = solicitante
            reserva.titulo = titulo
            reserva.data = data_obj
            reserva.hora_inicio = hora_inicio_obj
            reserva.hora_fim = hora_fim_obj
            reserva.observacao = observacao
            reserva.save()

            registrar_log(
                request.user,
                LogSistema.ACTION_EDICAO,
                "Sala de Reunião",
                f"Atualizou a reserva '{titulo}' para {data_obj.strftime('%d/%m/%Y')}"
            )
            messages.success(request, "Reserva da Sala de Reunião atualizada com sucesso!")
        else:
            ReservaSala.objects.create(
                solicitante=solicitante,
                titulo=titulo,
                data=data_obj,
                hora_inicio=hora_inicio_obj,
                hora_fim=hora_fim_obj,
                observacao=observacao
            )
            registrar_log(
                request.user,
                LogSistema.ACTION_CRIACAO,
                "Sala de Reunião",
                f"Agendou a reserva '{titulo}' ({solicitante}) para {data_obj.strftime('%d/%m/%Y')}"
            )
            messages.success(request, "Reunião agendada com sucesso!")

    return redirect("sala_reuniao")


@login_required(login_url="login")
@transaction.atomic
def excluir_reserva_sala(request, pk):
    reserva = get_object_or_404(ReservaSala, pk=pk)
    if request.method == "POST":
        titulo = reserva.titulo
        data_res = reserva.data.strftime("%d/%m/%Y")
        reserva.delete()

        registrar_log(
            request.user,
            LogSistema.ACTION_EXCLUSAO,
            "Sala de Reunião",
            f"Excluiu a reserva '{titulo}' do dia {data_res}"
        )
        messages.success(request, "Reserva excluída com sucesso.")
    return redirect(f"{reverse('sala_reuniao')}#gestao")
```

### Arquivo: `config\settings.py`
```python
"""
Django settings for config project.

Generated by 'django-admin startproject' using Django 6.1.2.
"""

from pathlib import Path
import os
import dj_database_url
from dotenv import load_dotenv

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / '.env')


# Quick-start development settings - unsuitable for production

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.getenv('SECRET_KEY', 'django-insecure-chave-temporaria-local')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = os.getenv('DEBUG', 'False').lower() in ('true', '1', 't')

# Configuração flexível de hosts autorizados (incluindo Render)
allowed_hosts_env = os.getenv('ALLOWED_HOSTS', '')
ALLOWED_HOSTS = [host.strip() for host in allowed_hosts_env.split(',') if host.strip()]
if not ALLOWED_HOSTS:
    ALLOWED_HOSTS = ['.onrender.com', 'localhost', '127.0.0.1']


# Application definition

INSTALLED_APPS = [
    # Django
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Terceiros
    'rest_framework',
    'django_htmx',
    'django_python3_ldap',  # Autenticação Active Directory

    # Aplicações do projeto
    'funcionarios',
    'agenda',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # Serve arquivos estáticos em produção
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django_htmx.middleware.HtmxMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'


# Database Configuration
# Suporta conexão via DATABASE_URL (Render/Neon) e fallback para banco de dados local (.env)

DATABASE_URL_ENV = os.getenv('DATABASE_URL')

if DATABASE_URL_ENV:
    DATABASES = {
        'default': dj_database_url.config(
            default=DATABASE_URL_ENV,
            conn_max_age=600,
            ssl_require=True
        )
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': os.getenv('DB_NAME', 'agenda_gte'),
            'USER': os.getenv('DB_USER', 'agenda_gte_user'),
            'PASSWORD': os.getenv('DB_PASSWORD', 'gte@123456'),
            'HOST': os.getenv('DB_HOST', 'localhost'),
            'PORT': os.getenv('DB_PORT', '5432'),
        }
    }


# Password validation

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
]


# Internationalization

LANGUAGE_CODE = 'pt-br'

TIME_ZONE = 'America/Sao_Paulo'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)

STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / 'staticfiles'

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'


# Email

EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'


# ==============================================================================
# CONFIGURAÇÕES DO ACTIVE DIRECTORY (django-python3-ldap)
# Condicionado para ligar apenas se ENABLE_LDAP for True ou se estiver explicitamente ativado
# ==============================================================================

# No Render (fora da rede), defina ENABLE_LDAP=False nas variáveis de ambiente.
# Na rede local, pode deixar True ou omitir (já que o padrão por defeito abaixo assume True se preferir, ou False para segurança).
ENABLE_LDAP = os.getenv('ENABLE_LDAP', 'True').lower() in ('true', '1', 't')

if ENABLE_LDAP:
    LDAP_AUTH_URL = os.getenv("LDAP_AUTH_URL", "ldap://172.21.0.12:389")
    LDAP_AUTH_ACTIVE_DIRECTORY_DOMAIN = "SERRA.LOCAL"
    LDAP_AUTH_FORMAT_USERNAME = "django_python3_ldap.utils.format_username_active_directory_principal"

    LDAP_AUTH_CONNECTION_USERNAME = os.getenv("LDAP_BIND_USER", "arthur.assis")
    LDAP_AUTH_CONNECTION_PASSWORD = os.getenv("LDAP_BIND_PASSWORD")

    LDAP_AUTH_SEARCH_BASE = "OU=GTE,OU=SEDU,OU=PMS,DC=SERRA,DC=LOCAL"
    LDAP_AUTH_OBJECT_CLASS = "user"

    LDAP_AUTH_USER_FIELDS = {
        "username": "sAMAccountName",
        "first_name": "givenName",
        "last_name": "sn",
        "email": "mail",
    }

    LDAP_AUTH_USER_LOOKUP_FIELDS = ("username",)

    AUTHENTICATION_BACKENDS = (
        'django_python3_ldap.auth.LDAPBackend',
        'django.contrib.auth.backends.ModelBackend',
    )
else:
    # Fora da rede / No Render: usa apenas a autenticação nativa do banco de dados do Django
    AUTHENTICATION_BACKENDS = (
        'django.contrib.auth.backends.ModelBackend',
    )

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {
            "level": "DEBUG",
            "class": "logging.StreamHandler",
        },
    },
    "loggers": {
        "django_python3_ldap": {
            "handlers": ["console"],
            "level": "DEBUG",
        },
    },
}
```

### Arquivo: `config\urls.py`
```python
from django.contrib import admin
from django.urls import include, path


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("agenda.urls")),
]
```

### Arquivo: `funcionarios\models.py`
```python
import calendar

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Atribuicao(models.Model):
    nome = models.CharField(
        max_length=255,
        unique=True,
        verbose_name="Nome da Atribuição"
    )

    class Meta:
        ordering = ["nome"]
        verbose_name = "Atribuição"
        verbose_name_plural = "Atribuições"

    def __str__(self):
        return self.nome


class Funcionario(models.Model):
    TURNO_MATUTINO = "matutino"
    TURNO_VESPERTINO = "vespertino"
    TURNO_INTEGRAL = "integral"

    TURNO_CHOICES = [
        (TURNO_MATUTINO, "Matutino"),
        (TURNO_VESPERTINO, "Vespertino"),
        (TURNO_INTEGRAL, "Dia todo"),
    ]

    MESES_CHOICES = [
        (1, "Janeiro"), (2, "Fevereiro"), (3, "Março"), (4, "Abril"),
        (5, "Maio"), (6, "Junho"), (7, "Julho"), (8, "Agosto"),
        (9, "Setembro"), (10, "Outubro"), (11, "Novembro"), (12, "Dezembro"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="funcionario",
        verbose_name="Usuário do sistema"
    )

    nome = models.CharField(max_length=100, verbose_name="Nome")
    cargo = models.CharField(max_length=100, blank=True, null=True, verbose_name="Cargo")
    turno = models.CharField(
        max_length=20,
        choices=TURNO_CHOICES,
        default=TURNO_INTEGRAL,
        verbose_name="Turno"
    )
    atribuicoes = models.ManyToManyField(
        Atribuicao,
        blank=True,
        related_name="funcionarios",
        verbose_name="Atribuições / O que faz no setor"
    )
    dia_aniversario = models.PositiveSmallIntegerField(
        blank=True,
        null=True,
        validators=[MinValueValidator(1), MaxValueValidator(31)],
        verbose_name="Dia do aniversário"
    )
    mes_aniversario = models.PositiveSmallIntegerField(
        blank=True,
        null=True,
        choices=MESES_CHOICES,
        verbose_name="Mês do aniversário"
    )
    ativo = models.BooleanField(default=True, verbose_name="Ativo")

    class Meta:
        ordering = ["nome"]
        verbose_name = "Funcionário"
        verbose_name_plural = "Funcionários"

    def __str__(self):
        return self.nome

    def clean(self):
        super().clean()
        dia, mes = self.dia_aniversario, self.mes_aniversario
        if bool(dia) != bool(mes):
            raise ValidationError(
                "Informe o dia e o mês do aniversário, ou deixe ambos em branco."
            )
        if dia and mes and dia > calendar.monthrange(2024, mes)[1]:
            raise ValidationError(
                {"dia_aniversario": "Este dia não existe no mês selecionado."}
            )

    @property
    def primeiro_nome(self):
        return self.nome.strip().split()[0] if self.nome else ""

    @property
    def primeiro_segundo_nome(self):
        if self.nome:
            partes = self.nome.strip().split()
            return f"{partes[0]} {partes[1]}" if len(partes) >= 2 else partes[0]
        return ""

    @property
    def iniciais(self):
        if self.nome:
            partes = self.nome.strip().split()
            return f"{partes[0][0]}{partes[1][0]}".upper() if len(partes) >= 2 else f"{partes[0][0]}".upper()
        return "GT"

    @property
    def aniversario_formatado(self):
        if self.dia_aniversario and self.mes_aniversario:
            return f"{self.dia_aniversario:02d}/{self.mes_aniversario:02d}"
        return "—"

    @property
    def lista_atribuicoes(self):
        """Retorna os nomes das atribuições vinculadas numa lista de strings."""
        return list(self.atribuicoes.values_list("nome", flat=True))
```

### Arquivo: `funcionarios\views.py`
```python
from django.shortcuts import render

# Create your views here.

```


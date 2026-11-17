from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils.text import slugify
from funcionarios.models import Funcionario


class TipoAtividade(models.Model):
    CATEGORIA_ATIVIDADE = "atividade"
    CATEGORIA_AFASTAMENTO = "afastamento"
    CATEGORIA_CHOICES = [
        (CATEGORIA_ATIVIDADE, "Atividade"),
        (CATEGORIA_AFASTAMENTO, "Afastamento"),
    ]

    nome = models.CharField(max_length=50, unique=True, verbose_name="Nome do Tipo")
    categoria = models.CharField(
        max_length=20,
        choices=CATEGORIA_CHOICES,
        default=CATEGORIA_ATIVIDADE,
        verbose_name="Categoria",
        help_text=(
            "Afastamentos (abono, férias, TRE, atestado...) não contam como tarefa "
            "e aparecem na situação da equipe com o nome do tipo."
        ),
    )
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

    @property
    def e_afastamento(self):
        return self.categoria == self.CATEGORIA_AFASTAMENTO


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
    concluida = models.BooleanField(
        default=False,
        verbose_name="Concluída / Assessorada",
        help_text="Indica se a visita técnica/assessoramento já foi realizada."
    )
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-data_inicio", "funcionario__nome"]
        verbose_name = "Atividade"
        verbose_name_plural = "Atividades"
        indexes = [
            models.Index(fields=["data_inicio", "data_fim"], name="atividade_periodo_idx"),
        ]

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
    data_hora = models.DateTimeField(auto_now_add=True, db_index=True, verbose_name="Data/Hora")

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


class OpcaoAssessoramento(models.Model):
    """Opção editável do formulário de Assessoramento (demandas e origens do chamado)."""

    CATEGORIA_DEMANDA = "demanda"
    CATEGORIA_ORIGEM = "origem"
    CATEGORIA_CHOICES = [
        (CATEGORIA_DEMANDA, "Descrição das Atividades/Demandas"),
        (CATEGORIA_ORIGEM, "Origem do Chamado/Atendimento"),
    ]

    categoria = models.CharField(max_length=10, choices=CATEGORIA_CHOICES, verbose_name="Lista")
    nome = models.CharField(max_length=255, verbose_name="Texto da opção")
    ordem = models.PositiveIntegerField(default=0, verbose_name="Ordem de exibição")
    ativo = models.BooleanField(
        default=True,
        verbose_name="Visível no formulário",
        help_text="Opções ocultas não aparecem para novas respostas, mas as respostas antigas são mantidas.",
    )

    class Meta:
        ordering = ["categoria", "ordem", "nome"]
        verbose_name = "Opção de Assessoramento"
        verbose_name_plural = "Opções de Assessoramento"
        constraints = [
            models.UniqueConstraint(fields=["categoria", "nome"], name="opcao_assessoramento_unica"),
        ]

    def __str__(self):
        return f"[{self.get_categoria_display()}] {self.nome}"


class RespostaAssessoramento(models.Model):
    """Resposta enviada no formulário de Assessoramento."""

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="respostas_assessoramento",
        verbose_name="Enviado por",
    )
    unidade = models.CharField(max_length=150, blank=True, verbose_name="Unidade de Ensino/Outros Setores")
    data = models.DateField(db_index=True, verbose_name="Data")
    origem = models.CharField(max_length=100, verbose_name="Origem do Chamado/Atendimento")
    demandas = models.JSONField(default=list, blank=True, verbose_name="Demandas selecionadas")
    outro = models.TextField(blank=True, verbose_name="Outro")
    criado_em = models.DateTimeField(auto_now_add=True, db_index=True, verbose_name="Carimbo de data/hora")
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-criado_em"]
        verbose_name = "Resposta de Assessoramento"
        verbose_name_plural = "Respostas de Assessoramento"

    def __str__(self):
        return f"Assessoramento {self.data:%d/%m/%Y} - {self.unidade or 'sem unidade'}"

    @property
    def descricao_texto(self):
        itens = [
            str(d).strip()
            for d in (self.demandas or [])
            if d and str(d).strip()
        ]
        outro = (self.outro or "").replace("\r\n", "\n").replace("\r", "\n").strip()

        if outro:
            itens = [
                d for d in itens
                if not d.casefold().startswith("outras demandas")
            ]

        blocos = []
        if itens:
            blocos.append("\n".join(itens))
        if outro:
            blocos.append(outro)

        return "\n\n".join(blocos)


class CategoriaTutorial(models.Model):
    nome = models.CharField("Nome da categoria", max_length=100, unique=True)
    slug = models.SlugField("Identificador (slug)", max_length=120, unique=True)
    icone = models.CharField("Ícone Bootstrap", max_length=60, default="bi-folder")
    ordem = models.PositiveIntegerField("Ordem", default=0)

    class Meta:
        ordering = ["ordem", "id"]
        verbose_name = "Categoria de Tutorial"
        verbose_name_plural = "Categorias de Tutoriais"

    def __str__(self):
        return self.nome

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nome)
        super().save(*args, **kwargs)


class TutorialModulo(models.Model):
    numero = models.PositiveIntegerField("Número do módulo", default=1)
    slug = models.SlugField("Identificador (slug)", max_length=140, unique=True)
    titulo = models.CharField("Título", max_length=200)
    subtitulo = models.TextField("Subtítulo", blank=True)
    resumo = models.TextField("Resumo do card", blank=True)
    categoria = models.ForeignKey(
        CategoriaTutorial,
        on_delete=models.PROTECT,
        related_name="tutoriais",
        verbose_name="Categoria",
    )
    icone = models.CharField("Ícone Bootstrap", max_length=60, default="bi-journal-bookmark")
    nivel = models.CharField("Nível", max_length=100, default="Nível 1 • Triagem e Rotina")
    tempo_estimado = models.CharField("Tempo estimado", max_length=30, default="20 min")
    tags = models.JSONField("Tags de busca", default=list, blank=True)
    guia = models.JSONField("Conteúdo do Guia Passo a Passo", default=dict, blank=True)
    simulador = models.JSONField("Configuração e Etapas do Simulador", default=dict, blank=True)
    ativo = models.BooleanField("Visível para os usuários", default=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["numero", "id"]
        verbose_name = "Módulo de Tutorial"
        verbose_name_plural = "Módulos de Tutoriais"

    def __str__(self):
        return f"Módulo {self.numero:02d} - {self.titulo}"

    def to_dict(self):
        return {
            "id": self.pk,
            "slug": self.slug,
            "numero": self.numero,
            "titulo": self.titulo,
            "subtitulo": self.subtitulo,
            "resumo": self.resumo,
            "categoria": self.categoria.nome,
            "icone": self.icone,
            "nivel": self.nivel,
            "tempo_estimado": self.tempo_estimado,
            "tags": self.tags or [],
            "guia": self.guia or {"objetivo": "", "passos": []},
            "simulador": self.simulador or {"etapas": []},
            "ativo": self.ativo,
        }


class ProgressoTutorial(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="progressos_tutoriais",
        verbose_name="Usuário",
    )
    tutorial_slug = models.SlugField(max_length=120, verbose_name="Módulo (Slug)")
    concluido = models.BooleanField(default=True, verbose_name="Concluído")
    melhor_percentual = models.PositiveSmallIntegerField(
        default=0, verbose_name="Melhor Aproveitamento (%)"
    )
    ultimo_percentual = models.PositiveSmallIntegerField(
        default=0, verbose_name="Último Aproveitamento (%)"
    )
    acertos = models.PositiveSmallIntegerField(default=0, verbose_name="Acertos de 1ª")
    total_etapas = models.PositiveSmallIntegerField(default=0, verbose_name="Total de Etapas")
    tentativas = models.PositiveSmallIntegerField(default=1, verbose_name="Tentativas")
    criado_em = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    atualizado_em = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")

    class Meta:
        verbose_name = "Progresso de Tutorial"
        verbose_name_plural = "Progressos de Tutoriais"
        constraints = [
            models.UniqueConstraint(
                fields=["usuario", "tutorial_slug"],
                name="unique_progresso_tutorial_usuario",
            )
        ]
        ordering = ["-atualizado_em"]

    def __str__(self):
        return f"{self.usuario} - {self.tutorial_slug} ({self.melhor_percentual}%)"


def garantir_tutoriais_iniciais():
    """
    Importa automaticamente os módulos e categorias de agenda/tutoriais_data.py
    na primeira execução, caso a tabela TutorialModulo ainda esteja vazia.
    """
    if TutorialModulo.objects.exists():
        return

    from agenda.tutoriais_data import CATEGORIAS_TUTORIAIS, TUTORIAIS

    mapa_categorias = {}
    for idx, cat in enumerate(CATEGORIAS_TUTORIAIS):
        if cat["slug"] == "todas":
            continue
        obj, _ = CategoriaTutorial.objects.get_or_create(
            nome=cat["nome"],
            defaults={
                "slug": slugify(cat["nome"]),
                "icone": cat.get("icone", "bi-folder"),
                "ordem": idx,
            },
        )
        mapa_categorias[cat["nome"]] = obj

    for item in TUTORIAIS:
        cat_nome = item.get("categoria", "Geral")
        cat_obj = mapa_categorias.get(cat_nome)
        if not cat_obj:
            cat_obj, _ = CategoriaTutorial.objects.get_or_create(
                nome=cat_nome,
                defaults={"slug": slugify(cat_nome), "icone": "bi-folder", "ordem": 99},
            )
            mapa_categorias[cat_nome] = cat_obj

        TutorialModulo.objects.get_or_create(
            slug=item["slug"],
            defaults={
                "numero": item.get("numero", 1),
                "titulo": item["titulo"],
                "subtitulo": item.get("subtitulo", ""),
                "resumo": item.get("resumo", ""),
                "categoria": cat_obj,
                "icone": item.get("icone", "bi-journal-bookmark"),
                "nivel": item.get("nivel", "Nível 1 • Triagem e Rotina"),
                "tempo_estimado": item.get("tempo_estimado", "20 min"),
                "tags": item.get("tags", []),
                "guia": item.get("guia", {"objetivo": "", "passos": []}),
                "simulador": item.get("simulador", {"etapas": []}),
                "ativo": True,
            },
        )
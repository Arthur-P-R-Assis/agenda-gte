from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from funcionarios.models import Funcionario


class TipoAtividade(models.Model):
    nome = models.CharField(max_length=50, unique=True, verbose_name="Nome do Tipo")
    cor = models.CharField(
        max_length=7,
        default="#0f5132",
        verbose_name="Cor em Hexadecimal",
        help_text="Ex: #0f5132 ou #dc2626"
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
        related_name="atividades",
        verbose_name="Funcionário"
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
        return f"{self.funcionario.nome} - {self.tipo.nome} ({self.data_inicio:%d/%m/%Y})"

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
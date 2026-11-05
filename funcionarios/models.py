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
        """
        Retorna os nomes das atribuições vinculadas numa lista de strings.

        Usa .all() (e não values_list) para respeitar um prefetch_related
        feito pela view: em listas, evita 1 consulta por funcionário.
        A ordenação vem do Meta.ordering de Atribuicao (por nome).
        """
        return [a.nome for a in self.atribuicoes.all()]
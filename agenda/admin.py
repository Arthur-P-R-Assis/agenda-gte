from django.contrib import admin
from .models import Atividade, LogSistema, ObservacaoGeral, TipoAtividade


@admin.register(TipoAtividade)
class TipoAtividadeAdmin(admin.ModelAdmin):
    list_display = ("nome", "cor")
    search_fields = ("nome",)


@admin.register(Atividade)
class AtividadeAdmin(admin.ModelAdmin):
    list_display = ("funcionario", "tipo", "data_inicio", "data_fim", "local")
    list_filter = ("tipo", "data_inicio")
    search_fields = ("funcionario__nome", "local", "descricao")


@admin.register(ObservacaoGeral)
class ObservacaoGeralAdmin(admin.ModelAdmin):
    list_display = ("data", "texto", "atualizado_em")
    search_fields = ("texto",)


@admin.register(LogSistema)
class LogSistemaAdmin(admin.ModelAdmin):
    list_display = ("data_hora", "usuario", "acao", "modelo", "descricao")
    list_filter = ("acao", "modelo", "data_hora")
    search_fields = ("usuario__username", "descricao", "modelo")
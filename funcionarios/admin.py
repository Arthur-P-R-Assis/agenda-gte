from django.contrib import admin
from django.contrib.auth.models import User
from .models import Funcionario, Atribuicao

# Remove restrições de formato do nome de usuário no Django admin
User._meta.get_field("username").validators = []


@admin.register(Atribuicao)
class AtribuicaoAdmin(admin.ModelAdmin):
    list_display = ("nome",)
    search_fields = ("nome",)


@admin.register(Funcionario)
class FuncionarioAdmin(admin.ModelAdmin):
    list_display = ("nome", "user", "cargo", "turno", "get_aniversario", "ativo")
    list_filter = ("turno", "mes_aniversario", "ativo")
    search_fields = ("nome", "cargo", "user__username")
    raw_id_fields = ["user"]
    filter_horizontal = ["atribuicoes"]

    @admin.display(description="Aniversário")
    def get_aniversario(self, obj):
        return obj.aniversario_formatado
from .auth_views import login_view, logout_view
from .agenda_views import agenda_dia, calendario_mes, dashboard
from .atividade_views import (
    adicionar_atividade,
    editar_atividade,
    excluir_atividade,
    editar_observacao,
)
from .admin_views import (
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
    tutorial_criar,
    tutorial_editar,
    gerenciar_tutoriais_admin,
)
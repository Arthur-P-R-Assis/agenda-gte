from django.urls import path
from django.views.generic import RedirectView
from . import views
from .views import agenda_views, reuniao_views
from .views.atividade_views import excluir_observacao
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
    tutorial_criar,
    tutorial_editar,
    gerenciar_tutoriais_admin,
)
from .views.assessoramento_views import (
    assessoramento,
    assessoramento_enviado,
    assessoramento_editar,
    concluir_visita_tecnica,
    cancelar_visita_tecnica,
)
from .views.assessoramento_admin_views import (
    gerenciar_opcoes_assessoramento,
    baixar_planilha_assessoramento,
    excluir_resposta_assessoramento,
)
from .views.tutorial_views import (
    lista_tutoriais,
    detalhe_tutorial,
    salvar_progresso_tutorial,
)
from .views.zabbix_views import (
    mapa_rede,
    mapa_rede_dados,
    mapa_rede_ping,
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

    # Mapa de Rede (Zabbix)
    path("mapa-rede/", mapa_rede, name="mapa_rede"),
    path("api/mapa-rede/", mapa_rede_dados, name="mapa_rede_dados"),
    path("api/mapa-rede/ping/", mapa_rede_ping, name="mapa_rede_ping"),

    # Assessoramento
    path("assessoramento/", assessoramento, name="assessoramento"),
    path("assessoramento/enviado/<int:pk>/", assessoramento_enviado, name="assessoramento_enviado"),
    path("assessoramento/<int:pk>/editar/", assessoramento_editar, name="assessoramento_editar"),
    path("assessoramento/visita/<int:pk>/concluir/", concluir_visita_tecnica, name="concluir_visita_tecnica"),
    path("assessoramento/visita/<int:pk>/cancelar/", cancelar_visita_tecnica, name="cancelar_visita_tecnica"),

    # Tutoriais e Simulador de Atendimento
    path("tutoriais/", lista_tutoriais, name="tutoriais"),
    path("tutoriais/<slug:slug>/", detalhe_tutorial, name="tutorial_detalhe"),
    path("tutoriais/<slug:slug>/salvar-progresso/", salvar_progresso_tutorial, name="salvar_progresso_tutorial"),

    # Painel do Administrador
    path("painel-admin/", painel_admin, name="painel_admin"),
    path("painel-admin/relatorio/", gerar_relatorio_excel, name="gerar_relatorio_excel"),
    path("painel-admin/backup-json/", exportar_backup_json, name="exportar_backup_json"),
    path("painel-admin/assessoramento/opcoes/", gerenciar_opcoes_assessoramento, name="gerenciar_opcoes_assessoramento"),
    path("painel-admin/assessoramento/planilha/", baixar_planilha_assessoramento, name="baixar_planilha_assessoramento"),
    path("painel-admin/assessoramento/resposta/<int:pk>/excluir/", excluir_resposta_assessoramento, name="excluir_resposta_assessoramento"),
    path("painel-admin/funcionario/adicionar/", adicionar_funcionario, name="adicionar_funcionario"),
    path("painel-admin/funcionario/<int:pk>/editar/", editar_funcionario, name="editar_funcionario"),
    path("painel-admin/funcionario/<int:pk>/excluir/", excluir_funcionario, name="excluir_funcionario"),
    path("painel-admin/tutoriais/novo/", tutorial_criar, name="tutorial_criar"),
    path("painel-admin/tutoriais/<int:pk>/editar/", tutorial_editar, name="tutorial_editar"),
    path("painel-admin/tutoriais/acao/", gerenciar_tutoriais_admin, name="gerenciar_tutoriais_admin"),

    # Tipos de Atividade
    path("painel-admin/tipo-atividade/adicionar/", adicionar_tipo_atividade, name="adicionar_tipo_atividade"),
    path("painel-admin/tipo-atividade/<int:pk>/editar/", editar_tipo_atividade, name="editar_tipo_atividade"),
    path("painel-admin/tipo-atividade/<int:pk>/excluir/", excluir_tipo_atividade, name="excluir_tipo_atividade"),

    # Atividades e Observações
    path("atividade/adicionar/", views.adicionar_atividade, name="adicionar_atividade"),
    path("atividade/<int:pk>/editar/", views.editar_atividade, name="editar_atividade"),
    path("atividade/<int:pk>/excluir/", views.excluir_atividade, name="excluir_atividade"),
    path("observacao/<str:data>/", views.editar_observacao, name="editar_observacao"),
    path("observacao/<str:data>/excluir/", excluir_observacao, name="excluir_observacao"),

    # Importação do Calendário Escolar via Texto Inteligente (IA)
    path("admin-painel/importar-calendario-texto/", importar_calendario_texto, name="importar_calendario_texto"),

    # Verificação leve para atualização automática em tempo real
    path("api/agenda/versao/", agenda_views.versao_agenda, name="versao_agenda"),
]
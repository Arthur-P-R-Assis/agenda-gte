from django.urls import path
from . import views

urlpatterns = [
    # Autenticação
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),

    # Visualizações Principais
    path("dashboard/", views.dashboard, name="dashboard"),
    path("", views.agenda_dia, name="agenda_dia"),
    path("mes/", views.calendario_mes, name="calendario_mes"),

    # Atribuições da Equipe
    path("atribuicoes/", views.atribuicoes_equipe, name="atribuicoes_equipe"),
    path("atribuicoes/<int:pk>/editar/", views.editar_atribuicao, name="editar_atribuicao"),

    # Painel do Administrador
    path("painel-admin/", views.painel_admin, name="painel_admin"),
    path("painel-admin/funcionario/adicionar/", views.adicionar_funcionario, name="adicionar_funcionario"),
    path("painel-admin/funcionario/<int:pk>/editar/", views.editar_funcionario, name="editar_funcionario"),
    path("painel-admin/funcionario/<int:pk>/excluir/", views.excluir_funcionario, name="excluir_funcionario"),
    # Tipos de Atividade
    path("painel-admin/tipo-atividade/adicionar/", views.adicionar_tipo_atividade, name="adicionar_tipo_atividade"),
    path("painel-admin/tipo-atividade/<int:pk>/editar/", views.editar_tipo_atividade, name="editar_tipo_atividade"),
    path("painel-admin/tipo-atividade/<int:pk>/excluir/", views.excluir_tipo_atividade, name="excluir_tipo_atividade"),
    
    # Atividades e Observações
    path("atividade/adicionar/", views.adicionar_atividade, name="adicionar_atividade"),
    path("atividade/<int:pk>/editar/", views.editar_atividade, name="editar_atividade"),
    path("atividade/<int:pk>/excluir/", views.excluir_atividade, name="excluir_atividade"),
    path("observacao/<str:data>/", views.editar_observacao, name="editar_observacao"),
]
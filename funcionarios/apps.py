from django.apps import AppConfig


class FuncionariosConfig(AppConfig):
    name = 'funcionarios'

from django.apps import AppConfig


class FuncionariosConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'funcionarios'

    def ready(id_self, *args, **kwargs):
        import funcionarios.signals  # noqa
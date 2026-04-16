from django.apps import AppConfig


class ConfectionsConfig(AppConfig):
    name = 'apps.confections'
    label = 'confections'

    def ready(self):
        import apps.confections.signals

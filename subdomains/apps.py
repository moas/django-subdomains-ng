from django.apps import AppConfig


class SubdomainsConfig(AppConfig):
    name = 'subdomains'

    def ready(self):
        from . import checks  # noqa: F401

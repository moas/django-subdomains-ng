from collections.abc import Mapping

from django.conf import settings
from django.core.checks import Error, Tags, register
from django.core.exceptions import ImproperlyConfigured
from django.urls import get_resolver


@register(Tags.urls)
def check_subdomain_urlconfs(app_configs, **kwargs):
    urlconfs = getattr(settings, 'SUBDOMAIN_URLCONFS', {})
    if not isinstance(urlconfs, Mapping):
        return [Error('SUBDOMAIN_URLCONFS must be a mapping.', id='subdomains.E001')]

    errors = []
    for subdomain, urlconf in urlconfs.items():
        if subdomain is not None and not isinstance(subdomain, str):
            errors.append(Error(
                f'SUBDOMAIN_URLCONFS has an invalid subdomain {subdomain!r} for {urlconf!r}.',
                id='subdomains.E002',
            ))
            continue
        try:
            if urlconf is None or urlconf == '' or urlconf == 0:
                raise ValueError('A URLconf is required.')
            get_resolver(urlconf).url_patterns
        except (ImportError, AttributeError, TypeError, ImproperlyConfigured, ValueError) as exc:
            errors.append(Error(
                f'SUBDOMAIN_URLCONFS[{subdomain!r}] has an invalid URLconf {urlconf!r}: {exc}',
                id='subdomains.E003',
            ))
    return errors

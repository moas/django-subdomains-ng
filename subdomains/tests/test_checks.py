from django.core.checks import run_checks
from django.test import SimpleTestCase, override_settings
from django.urls import path

from subdomains.tests.urls import api


class SubdomainURLconfChecksTests(SimpleTestCase):
    def errors(self):
        return [error for error in run_checks(tags=['urls']) if error.id.startswith('subdomains.')]

    def test_valid_urlconfs(self):
        for urlconfs in ({}, {None: 'subdomains.tests.urls.api', 'api': api},
                         {'api': (path('', lambda request: None),)}, {'api': ()}):
            with self.subTest(urlconfs=urlconfs), override_settings(SUBDOMAIN_URLCONFS=urlconfs):
                self.assertEqual(self.errors(), [])

    @override_settings(SUBDOMAIN_URLCONFS=['invalid'])
    def test_non_mapping(self):
        self.assertEqual(self.errors()[0].id, 'subdomains.E001')

    @override_settings(SUBDOMAIN_URLCONFS={42: 'subdomains.tests.urls.api'})
    def test_invalid_key(self):
        error = self.errors()[0]
        self.assertEqual(error.id, 'subdomains.E002')
        self.assertIn('42', error.msg)
        self.assertIn('subdomains.tests.urls.api', error.msg)

    def test_invalid_urlconfs(self):
        for urlconf in ('subdomains.tests.urls.missing', 'subdomains.tests', None, '', 0, []):
            with self.subTest(urlconf=urlconf), override_settings(SUBDOMAIN_URLCONFS={'bad': urlconf}):
                error = self.errors()[0]
                self.assertEqual(error.id, 'subdomains.E003')
                self.assertIn("'bad'", error.msg)
                self.assertIn(repr(urlconf), error.msg)

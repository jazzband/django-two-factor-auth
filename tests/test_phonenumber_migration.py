from importlib import import_module
from unittest.mock import MagicMock

from django.core.management import call_command
from django.db import connection
from django.test import TransactionTestCase


class PhonenumberMigrationReversibleTest(TransactionTestCase):
    def test_create_phone_device_is_reversible(self):
        migration_mod = import_module(
            "two_factor.plugins.phonenumber.migrations.0001_squashed_0001_initial"
        )
        operation = migration_mod.CreatePhoneDevice()
        self.assertTrue(operation.reversible)

        try:
            call_command("migrate", "phonenumber", "zero", verbosity=0)
            self.assertNotIn(
                "two_factor_phonedevice",
                connection.introspection.table_names(),
            )
            # No-op when table is already absent
            mock_editor = MagicMock()
            mock_editor.connection.introspection.table_names.return_value = []
            operation.database_backwards("phonenumber", mock_editor, None, None)
        finally:
            call_command("migrate", "phonenumber", verbosity=0)

        self.assertIn(
            "two_factor_phonedevice",
            connection.introspection.table_names(),
        )

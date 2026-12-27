from django.apps import apps
from django.core.management import call_command
from django.db import connection
from django.db.migrations.recorder import MigrationRecorder
from django.test import TransactionTestCase


PHONE_DEVICE_TABLE = "two_factor_phonedevice"


class PhoneNumberMigrationTest(TransactionTestCase):
    def _has_phone_device_table(self):
        return PHONE_DEVICE_TABLE in connection.introspection.table_names()

    def test_initial_migration_creates_missing_table(self):
        """Enabling the phonenumber plugin after two_factor was migrated creates its table."""
        self.assertTrue(self._has_phone_device_table())

        MigrationRecorder(connection).record_unapplied("phonenumber", "0001_initial")
        with connection.schema_editor() as editor:
            editor.delete_model(apps.get_model("phonenumber", "PhoneDevice"))
        self.assertFalse(self._has_phone_device_table())

        call_command("migrate", "phonenumber", "0001_initial", verbosity=0)

        self.assertTrue(self._has_phone_device_table())

    def test_existing_table_is_left_alone(self):
        """An older two_factor install that already created the table still migrates."""
        self.assertTrue(self._has_phone_device_table())

        call_command("migrate", "phonenumber", "0001_initial", verbosity=0)

        self.assertTrue(self._has_phone_device_table())

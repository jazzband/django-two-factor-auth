from django.conf import settings
from django.db import migrations, models

import django_otp.util
import phonenumber_field.modelfields

import two_factor.plugins.phonenumber.models


class CreatePhoneDevice(migrations.operations.base.Operation):
    """Create the PhoneDevice table unless an older two_factor install made it already.

    The database can be in two states when this migration runs. Upgrading from an
    older version that created the table in the two_factor app means it already
    exists and must be left alone. On a fresh install, or when the plugin is
    enabled after two_factor was migrated, the table has to be created.
    """

    reversible = False
    create_model_operation = migrations.CreateModel(
        name='PhoneDevice',
        fields=[
            ('id',
             models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('name', models.CharField(help_text='The human-readable name of this device.', max_length=64)),
            ('confirmed', models.BooleanField(default=True, help_text='Is this device ready for use?')),
            ('throttling_failure_timestamp', models.DateTimeField(
                blank=True, default=None,
                help_text='A timestamp of the last failed verification attempt. '
                'Null if last attempt succeeded.',
                null=True)),
            ('throttling_failure_count',
             models.PositiveIntegerField(default=0, help_text='Number of successive failed attempts.')),
            ('number', phonenumber_field.modelfields.PhoneNumberField(max_length=128, region=None)),
            ('key', models.CharField(default=django_otp.util.random_hex,
                                     help_text='Hex-encoded secret key',
                                     max_length=40,
                                     validators=[two_factor.plugins.phonenumber.models.key_validator])),
            ('method',
             models.CharField(choices=[('call', 'Phone Call'), ('sms', 'Text Message')], max_length=4,
                              verbose_name='method')),
            ('user', models.ForeignKey(help_text='The user that this device belongs to.',
                                       on_delete=models.deletion.CASCADE,
                                       to=settings.AUTH_USER_MODEL)),
        ],
        options={
            'db_table': 'two_factor_phonedevice',
        },
    )

    def state_forwards(self, app_label, state):
        self.create_model_operation.state_forwards(app_label, state)

    def database_forwards(self, app_label, schema_editor, from_state, to_state):
        if "two_factor_phonedevice" not in schema_editor.connection.introspection.table_names():
            to_state = from_state.clone()
            self.create_model_operation.state_forwards(app_label, to_state)
            self.create_model_operation.database_forwards(app_label, schema_editor, from_state, to_state)

    def describe(self):
        return "Create PhoneDevice"

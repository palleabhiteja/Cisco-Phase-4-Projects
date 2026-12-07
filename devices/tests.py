from django.contrib import admin
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase
from io import StringIO
from django.urls import reverse
from .admin import DeviceAdmin
from .models import Device


class DeviceModelTests(TestCase):
	def make_device(self, **overrides):
		values = {
			'device_id': 'RTR-001',
			'device_name': 'Core Router',
			'device_type': Device.DeviceType.ROUTER,
			'ip_address': '10.0.0.1',
			'location': 'Chennai',
		}
		values.update(overrides)
		return Device.objects.create(**values)

	def test_status_defaults_to_online(self):
		device = self.make_device()

		self.assertEqual(device.status, Device.Status.ONLINE)

	def test_device_id_is_unique(self):
		self.make_device()

		with self.assertRaises(IntegrityError), transaction.atomic():
			self.make_device(device_name='Duplicate ID')

	def test_string_representation_contains_id_and_name(self):
		device = self.make_device()

		self.assertEqual(str(device), 'RTR-001 - Core Router')


class DeviceAdminTests(TestCase):
	def test_device_is_registered_with_expected_admin_controls(self):
		self.assertTrue(admin.site.is_registered(Device))
		model_admin = admin.site._registry[Device]

		self.assertIsInstance(model_admin, DeviceAdmin)
		self.assertEqual(
			model_admin.list_display,
			('device_id', 'device_name', 'device_type', 'ip_address', 'status', 'location'),
		)
		self.assertEqual(model_admin.search_fields, ('device_id', 'device_name', 'ip_address'))
		self.assertEqual(model_admin.list_filter, ('device_type', 'status'))
		self.assertEqual(model_admin.ordering, ('device_id',))


class DeviceViewTests(TestCase):
	def setUp(self):
		Device.objects.create(
			device_id='RTR-001',
			device_name='Core Router',
			device_type=Device.DeviceType.ROUTER,
			ip_address='10.1.0.1',
			status=Device.Status.ONLINE,
			location='Chennai',
		)
		Device.objects.create(
			device_id='SWT-001',
			device_name='Office Switch',
			device_type=Device.DeviceType.SWITCH,
			ip_address='10.2.0.2',
			status=Device.Status.OFFLINE,
			location='Bengaluru',
		)
		Device.objects.create(
			device_id='SRV-001',
			device_name='Core Database',
			device_type=Device.DeviceType.SERVER,
			ip_address='10.1.0.3',
			status=Device.Status.ONLINE,
			location='Chennai',
		)

	def test_dashboard_totals_are_derived_from_database(self):
		response = self.client.get(reverse('devices:dashboard'))

		self.assertEqual(response.status_code, 200)
		self.assertEqual(response.context['totals'], {
			'total': 3,
			'online': 2,
			'offline': 1,
			'locations': 2,
		})

	def test_inventory_lists_device_fields_and_admin_add_link(self):
		response = self.client.get(reverse('devices:device_list'))

		self.assertContains(response, 'Core Router')
		self.assertContains(response, 'RTR-001')
		self.assertContains(response, '10.1.0.1')
		self.assertContains(response, reverse('admin:devices_device_add'))

	def test_search_matches_name_id_ip_and_location(self):
		for query, expected in (
			('Office', 'SWT-001'),
			('RTR-001', 'Core Router'),
			('10.1.0.3', 'Core Database'),
			('Bengaluru', 'Office Switch'),
		):
			with self.subTest(query=query):
				response = self.client.get(reverse('devices:device_list'), {'q': query})

				self.assertContains(response, expected)
				self.assertEqual(len(response.context['devices']), 1)

	def test_type_and_status_filters_can_be_combined(self):
		response = self.client.get(reverse('devices:device_list'), {
			'device_type': Device.DeviceType.ROUTER,
			'status': Device.Status.ONLINE,
		})

		self.assertEqual(list(response.context['devices'].values_list('device_id', flat=True)), ['RTR-001'])

	def test_invalid_filter_values_are_ignored(self):
		response = self.client.get(reverse('devices:device_list'), {
			'device_type': 'Unknown',
			'status': 'Unknown',
		})

		self.assertEqual(len(response.context['devices']), 3)
		self.assertEqual(response.context['selected_device_type'], '')
		self.assertEqual(response.context['selected_status'], '')

	def test_inventory_empty_state(self):
		Device.objects.all().delete()

		response = self.client.get(reverse('devices:device_list'))

		self.assertContains(response, 'No devices match')
		self.assertContains(response, 'There are no inventory records for these filters.')


class SeedDevicesCommandTests(TestCase):
	def run_seed_command(self):
		output = StringIO()
		call_command('seed_devices', stdout=output)
		return output.getvalue()

	def test_seed_creates_expected_devices_and_orm_filter_counts(self):
		self.run_seed_command()

		self.assertEqual(Device.objects.count(), 15)
		self.assertEqual(Device.objects.filter(status=Device.Status.ONLINE).count(), 11)
		self.assertEqual(Device.objects.filter(status=Device.Status.OFFLINE).count(), 4)
		self.assertEqual(Device.objects.filter(device_type=Device.DeviceType.ROUTER).count(), 5)
		self.assertEqual(Device.objects.filter(device_type=Device.DeviceType.SWITCH).count(), 5)
		self.assertEqual(Device.objects.filter(device_type=Device.DeviceType.SERVER).count(), 5)
		self.assertEqual(Device.objects.values('location').distinct().count(), 5)
		self.assertEqual(Device.objects.filter(location='Chennai').count(), 3)
		self.assertEqual(Device.objects.filter(device_name__icontains='core').count(), 2)

	def test_second_run_is_idempotent(self):
		self.run_seed_command()

		output = self.run_seed_command()

		self.assertEqual(Device.objects.count(), 15)
		self.assertIn('Created: 0', output)
		self.assertIn('Already existed: 15', output)
		self.assertIn('Current total devices: 15', output)

	def test_existing_seed_id_is_not_overwritten(self):
		existing = Device.objects.create(
			device_id='RTR-CHN-001',
			device_name='Learner Custom Router',
			device_type=Device.DeviceType.ROUTER,
			ip_address='192.168.10.1',
			status=Device.Status.OFFLINE,
			location='Learner Lab',
		)

		output = self.run_seed_command()

		existing.refresh_from_db()
		self.assertEqual(existing.device_name, 'Learner Custom Router')
		self.assertEqual(existing.ip_address, '192.168.10.1')
		self.assertEqual(existing.status, Device.Status.OFFLINE)
		self.assertEqual(Device.objects.count(), 15)
		self.assertIn('Created: 14', output)
		self.assertIn('Already existed: 1', output)

	def test_unrelated_learner_records_are_preserved(self):
		Device.objects.create(
			device_id='LAB-CUSTOM-01',
			device_name='Learner Lab Gateway',
			device_type=Device.DeviceType.ROUTER,
			ip_address='192.168.20.1',
			location='Learner Lab',
		)

		output = self.run_seed_command()

		self.assertEqual(Device.objects.count(), 16)
		self.assertTrue(Device.objects.filter(device_id='LAB-CUSTOM-01').exists())
		self.assertIn('Current total devices: 16', output)

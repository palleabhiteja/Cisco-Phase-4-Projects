from django.core.management.base import BaseCommand
from devices.models import Device


SEED_DEVICES = [
    {'device_id': 'RTR-CHN-001', 'device_name': 'Chennai Core Router', 'device_type': Device.DeviceType.ROUTER, 'ip_address': '10.10.1.1', 'status': Device.Status.ONLINE, 'location': 'Chennai'},
    {'device_id': 'RTR-BLR-001', 'device_name': 'Bengaluru Edge Router', 'device_type': Device.DeviceType.ROUTER, 'ip_address': '10.10.2.1', 'status': Device.Status.ONLINE, 'location': 'Bengaluru'},
    {'device_id': 'RTR-HYD-001', 'device_name': 'Hyderabad Core Router', 'device_type': Device.DeviceType.ROUTER, 'ip_address': '10.10.3.1', 'status': Device.Status.ONLINE, 'location': 'Hyderabad'},
    {'device_id': 'RTR-CBE-001', 'device_name': 'Coimbatore Branch Router', 'device_type': Device.DeviceType.ROUTER, 'ip_address': '10.10.4.1', 'status': Device.Status.ONLINE, 'location': 'Coimbatore'},
    {'device_id': 'RTR-MUM-001', 'device_name': 'Mumbai Edge Router', 'device_type': Device.DeviceType.ROUTER, 'ip_address': '10.10.5.1', 'status': Device.Status.OFFLINE, 'location': 'Mumbai'},
    {'device_id': 'SWT-CHN-001', 'device_name': 'Chennai Distribution Switch', 'device_type': Device.DeviceType.SWITCH, 'ip_address': '10.20.1.2', 'status': Device.Status.ONLINE, 'location': 'Chennai'},
    {'device_id': 'SWT-BLR-001', 'device_name': 'Bengaluru Office Switch', 'device_type': Device.DeviceType.SWITCH, 'ip_address': '10.20.2.2', 'status': Device.Status.ONLINE, 'location': 'Bengaluru'},
    {'device_id': 'SWT-HYD-001', 'device_name': 'Hyderabad Access Switch', 'device_type': Device.DeviceType.SWITCH, 'ip_address': '10.20.3.2', 'status': Device.Status.ONLINE, 'location': 'Hyderabad'},
    {'device_id': 'SWT-CBE-001', 'device_name': 'Coimbatore Access Switch', 'device_type': Device.DeviceType.SWITCH, 'ip_address': '10.20.4.2', 'status': Device.Status.OFFLINE, 'location': 'Coimbatore'},
    {'device_id': 'SWT-MUM-001', 'device_name': 'Mumbai Data Center Switch', 'device_type': Device.DeviceType.SWITCH, 'ip_address': '10.20.5.2', 'status': Device.Status.ONLINE, 'location': 'Mumbai'},
    {'device_id': 'SRV-CHN-001', 'device_name': 'Chennai Application Server', 'device_type': Device.DeviceType.SERVER, 'ip_address': '10.30.1.10', 'status': Device.Status.ONLINE, 'location': 'Chennai'},
    {'device_id': 'SRV-BLR-001', 'device_name': 'Bengaluru Backup Server', 'device_type': Device.DeviceType.SERVER, 'ip_address': '10.30.2.10', 'status': Device.Status.OFFLINE, 'location': 'Bengaluru'},
    {'device_id': 'SRV-HYD-001', 'device_name': 'Hyderabad Database Server', 'device_type': Device.DeviceType.SERVER, 'ip_address': '10.30.3.10', 'status': Device.Status.ONLINE, 'location': 'Hyderabad'},
    {'device_id': 'SRV-CBE-001', 'device_name': 'Coimbatore File Server', 'device_type': Device.DeviceType.SERVER, 'ip_address': '10.30.4.10', 'status': Device.Status.OFFLINE, 'location': 'Coimbatore'},
    {'device_id': 'SRV-MUM-001', 'device_name': 'Mumbai Monitoring Server', 'device_type': Device.DeviceType.SERVER, 'ip_address': '10.30.5.10', 'status': Device.Status.ONLINE, 'location': 'Mumbai'},
]


class Command(BaseCommand):
    help = 'Create the standard NetPulse demo devices without changing existing records.'

    def handle(self, *args, **options):
        created_count = 0
        existing_count = 0

        for device_defaults in SEED_DEVICES:
            _, created = Device.objects.get_or_create(
                device_id=device_defaults['device_id'],
                defaults={key: value for key, value in device_defaults.items() if key != 'device_id'},
            )
            if created:
                created_count += 1
            else:
                existing_count += 1

        self.stdout.write(f'Created: {created_count}')
        self.stdout.write(f'Already existed: {existing_count}')
        self.stdout.write(f'Current total devices: {Device.objects.count()}')
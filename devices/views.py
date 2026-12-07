from django.db.models import Count, Q
from django.shortcuts import render
from .models import Device


def dashboard(request):
	totals = Device.objects.aggregate(
		total=Count('pk'),
		online=Count('pk', filter=Q(status=Device.Status.ONLINE)),
		offline=Count('pk', filter=Q(status=Device.Status.OFFLINE)),
	)
	totals['locations'] = Device.objects.values('location').distinct().count()
	recent_devices = Device.objects.order_by('-created_at', 'device_id')[:5]
	return render(request, 'devices/dashboard.html', {
		'totals': totals,
		'recent_devices': recent_devices,
	})


def device_list(request):
	search = request.GET.get('q', '').strip()
	selected_device_type = request.GET.get('device_type', '')
	selected_status = request.GET.get('status', '')
	devices = Device.objects.all()

	if search:
		devices = devices.filter(
			Q(device_name__icontains=search)
			| Q(device_id__icontains=search)
			| Q(ip_address__icontains=search)
			| Q(location__icontains=search)
		)
	if selected_device_type in Device.DeviceType.values:
		devices = devices.filter(device_type=selected_device_type)
	else:
		selected_device_type = ''
	if selected_status in Device.Status.values:
		devices = devices.filter(status=selected_status)
	else:
		selected_status = ''

	return render(request, 'devices/device_list.html', {
		'devices': devices,
		'search': search,
		'device_types': Device.DeviceType.choices,
		'statuses': Device.Status.choices,
		'selected_device_type': selected_device_type,
		'selected_status': selected_status,
	})

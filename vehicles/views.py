from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import VehicleForm
from .models import Vehicle


def vehicle_list(request):
    query = request.GET.get('q', '').strip()
    vehicles = Vehicle.objects.select_related('customer').all()
    if query:
        vehicles = vehicles.filter(
            Q(plate_number__icontains=query)
            | Q(car_model__icontains=query)
            | Q(car_color__icontains=query)
            | Q(customer__full_name__icontains=query)
        )
    return render(request, 'vehicles/vehicle_list.html', {
        'vehicles': vehicles,
        'query': query,
    })


def vehicle_create(request):
    form = VehicleForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        vehicle = form.save()
        messages.success(request, f'Vehicle "{vehicle}" registered.')
        return redirect('vehicles:list')
    return render(request, 'vehicles/vehicle_form.html', {
        'form': form,
        'title': 'Register Vehicle',
    })


def vehicle_update(request, pk):
    vehicle = get_object_or_404(Vehicle, pk=pk)
    form = VehicleForm(request.POST or None, instance=vehicle)
    if request.method == 'POST' and form.is_valid():
        vehicle = form.save()
        messages.success(request, f'Vehicle "{vehicle}" updated.')
        return redirect('vehicles:list')
    return render(request, 'vehicles/vehicle_form.html', {
        'form': form,
        'title': 'Edit Vehicle',
        'vehicle': vehicle,
    })


def vehicle_delete(request, pk):
    vehicle = get_object_or_404(Vehicle, pk=pk)
    if request.method == 'POST':
        label = str(vehicle)
        vehicle.delete()
        messages.success(request, f'Vehicle "{label}" deleted.')
        return redirect('vehicles:list')
    return render(request, 'vehicles/vehicle_confirm_delete.html', {
        'vehicle': vehicle,
    })

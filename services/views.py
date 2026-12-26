from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ServiceForm
from .models import Service


def service_list(request):
    query = request.GET.get('q', '').strip()
    services = Service.objects.all()
    if query:
        services = services.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )
    return render(request, 'services/service_list.html', {
        'services': services,
        'query': query,
    })


def service_create(request):
    form = ServiceForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        service = form.save()
        messages.success(request, f'Service "{service.name}" added.')
        return redirect('services:list')
    return render(request, 'services/service_form.html', {
        'form': form,
        'title': 'Add Service',
    })


def service_update(request, pk):
    service = get_object_or_404(Service, pk=pk)
    form = ServiceForm(request.POST or None, instance=service)
    if request.method == 'POST' and form.is_valid():
        service = form.save()
        messages.success(request, f'Service "{service.name}" updated.')
        return redirect('services:list')
    return render(request, 'services/service_form.html', {
        'form': form,
        'title': 'Edit Service',
        'service': service,
    })


def service_delete(request, pk):
    service = get_object_or_404(Service, pk=pk)
    if request.method == 'POST':
        name = service.name
        service.delete()
        messages.success(request, f'Service "{name}" deleted.')
        return redirect('services:list')
    return render(request, 'services/service_confirm_delete.html', {
        'service': service,
    })

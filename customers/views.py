from django.contrib import messages
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CustomerForm
from .models import Customer


def customer_list(request):
    query = request.GET.get('q', '').strip()
    customers = Customer.objects.annotate(vehicle_count=Count('vehicles'))
    if query:
        customers = customers.filter(
            Q(full_name__icontains=query)
            | Q(phone__icontains=query)
            | Q(address__icontains=query)
        )
    return render(request, 'customers/customer_list.html', {
        'customers': customers,
        'query': query,
    })


def customer_create(request):
    form = CustomerForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        customer = form.save()
        messages.success(request, f'Customer "{customer.full_name}" added.')
        return redirect('customers:list')
    return render(request, 'customers/customer_form.html', {
        'form': form,
        'title': 'Add Customer',
    })


def customer_update(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    form = CustomerForm(request.POST or None, instance=customer)
    if request.method == 'POST' and form.is_valid():
        customer = form.save()
        messages.success(request, f'Customer "{customer.full_name}" updated.')
        return redirect('customers:list')
    return render(request, 'customers/customer_form.html', {
        'form': form,
        'title': 'Edit Customer',
        'customer': customer,
    })


def customer_delete(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        name = customer.full_name
        customer.delete()
        messages.success(request, f'Customer "{name}" deleted.')
        return redirect('customers:list')
    return render(request, 'customers/customer_confirm_delete.html', {
        'customer': customer,
    })

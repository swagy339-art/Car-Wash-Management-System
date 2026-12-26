"""URL configuration for carwash_project."""

from django.contrib import admin
from django.contrib.staticfiles.storage import staticfiles_storage
from django.urls import include, path
from django.views.generic.base import RedirectView

from . import views

urlpatterns = [
    path('favicon.ico', RedirectView.as_view(url=staticfiles_storage.url('images/logo.svg'))),
    path('admin/', admin.site.urls),
    path('', views.dashboard, name='dashboard'),
    path('customers/', include('customers.urls')),
    path('vehicles/', include('vehicles.urls')),
    path('services/', include('services.urls')),
    path('bookings/', include('bookings.urls')),
]

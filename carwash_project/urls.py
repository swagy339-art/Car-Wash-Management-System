"""URL configuration for carwash_project."""

from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.contrib.staticfiles.storage import staticfiles_storage
from django.urls import include, path
from django.views.generic.base import RedirectView

from . import views
from .forms import StaffAuthenticationForm

admin.site.site_header = 'Suds & Shine Administration'
admin.site.site_title = 'Suds & Shine Admin'
admin.site.index_title = 'Car Wash Management'

urlpatterns = [
    path('favicon.ico', RedirectView.as_view(url=staticfiles_storage.url('images/logo.svg'))),
    path('admin/', admin.site.urls),
    # Staff login/logout (POST-only logout for CSRF safety). Public pages do not require login.
    path(
        'accounts/login/',
        auth_views.LoginView.as_view(
            template_name='registration/login.html',
            authentication_form=StaffAuthenticationForm,
        ),
        name='login',
    ),
    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='registration/login.html',
            authentication_form=StaffAuthenticationForm,
        ),
        name='login-short',
    ),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout-short'),
    path('', views.dashboard, name='dashboard'),
    path('customers/', include('customers.urls')),
    path('vehicles/', include('vehicles.urls')),
    path('services/', include('services.urls')),
    path('bookings/', include('bookings.urls')),
]

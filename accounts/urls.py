
from django.urls import path
from . import views

urlpatterns = [
    # Registration
    path('customer/register/', views.customer_register, name='customer_register'),
    path('provider/register/', views.provider_register, name='provider_register'),

    # Login and Logout
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('', views.home, name='home'),
    path('provider/profile/', views.provider_profile, name='provider_profile'),
    path('provider/profile/edit/', views.edit_provider_profile, name='edit_provider_profile'),
    path('provider/availability/', views.manage_availability, name='manage_availability'),
    path(
    'provider/availability/delete/<int:availability_id>/',
    views.delete_availability,
    name='delete_availability'
),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
]

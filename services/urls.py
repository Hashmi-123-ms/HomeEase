from django.urls import path
from . import views

urlpatterns = [
    path('add/', views.add_service, name='add_service'),
    path('my-services/', views.my_services, name='my_services'),

    # Customer service browsing
    path('all/', views.service_list, name='service_list'),
    path('<int:service_id>/', views.service_detail, name='service_detail'),
]
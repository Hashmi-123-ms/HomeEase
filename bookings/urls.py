
from django.urls import path
from . import views

urlpatterns = [
    path('create/<int:service_id>/', views.create_booking, name='create_booking'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('provider-bookings/', views.provider_bookings, name='provider_bookings'),
    path('update-status/<int:booking_id>/', views.update_booking_status, name='update_booking_status'),
    path(
    'payment/<int:booking_id>/',
    views.make_payment,
    name='make_payment'
),
    path(
    'payment/process/<int:booking_id>/',
    views.process_payment,
    name='process_payment'
),
path(
    'review/<int:booking_id>/',
    views.add_review,
    name='add_review'
),
path('my-notifications/', views.my_notifications, name='my_notifications'),
path(
    'notification/read/<int:notification_id>/',
    views.mark_notification_read,
    name='mark_notification_read'
),
path(
    'provider-earnings/',
    views.provider_earnings,
    name='provider_earnings'
),
path(
    'cancel/<int:booking_id>/',
    views.cancel_booking,
    name='cancel_booking'
),
]

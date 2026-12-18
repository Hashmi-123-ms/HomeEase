
from django.contrib import admin
from .models import Booking, Payment, Review, Notification 



@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'customer',
        'service',
        'get_provider',
        'booking_date',
        'booking_time',
        'status',
    )

    list_filter = (
        'status',
        'booking_date',
        'service__category',
    )

    search_fields = (
        'customer__username',
        'customer__email',
        'service__name',
        'service__provider__user__username',
    )

    date_hierarchy = 'booking_date'

    def get_provider(self, obj):
        return obj.service.provider.user.username

    get_provider.short_description = 'Provider'



@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'booking',
        'amount',
        'payment_method',
        'payment_status',
        'created_at',
    )

    list_filter = (
        'payment_method',
        'payment_status',
        'created_at',
    )

    search_fields = (
        'booking__customer__username',
        'transaction_id',
    )



@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'customer',
        'service',
        'rating',
        'created_at',
    )

    list_filter = ('rating', 'created_at')

    search_fields = (
        'customer__username',
        'service__name',
        'comment',
    )   

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'recipient', 'message', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at')
    search_fields = ('recipient__username', 'message')
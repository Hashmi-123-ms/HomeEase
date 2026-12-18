
from django.contrib import admin
from .models import (
    CustomerProfile,
    ProviderProfile,
    ProviderAvailability
)


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'get_email',
        'phone',
        'address',
    )

    search_fields = (
        'user__username',
        'user__email',
        'phone',
        'address',
    )

    def get_email(self, obj):
        return obj.user.email

    get_email.short_description = 'Email'


@admin.register(ProviderProfile)
class ProviderProfileAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'get_email',
        'phone',
        'experience',
        'verification_status',
    )

    list_filter = ('verification_status',)

    search_fields = (
        'user__username',
        'user__email',
        'phone',
        'address',
    )

    list_editable = ('verification_status',)

    def get_email(self, obj):
        return obj.user.email

    get_email.short_description = 'Email'


@admin.register(ProviderAvailability)
class ProviderAvailabilityAdmin(admin.ModelAdmin):

    list_display = (
        'provider',
        'day',
        'start_time',
        'end_time',
        'is_available',
    )

    list_filter = ('day', 'is_available')

    search_fields = ('provider__user__username',)
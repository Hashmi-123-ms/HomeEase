
from django.db import models
from django.contrib.auth.models import User


class CustomerProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='customer_profile'
    )
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    profile_image = models.ImageField(
        upload_to='customer_profiles/',
        blank=True,
        null=True
    )

    def __str__(self):
        return self.user.username


class ProviderProfile(models.Model):
    VERIFICATION_STATUS = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='provider_profile'
    )
    phone = models.CharField(max_length=15)
    address = models.TextField()
    experience = models.PositiveIntegerField(default=0)
    description = models.TextField(blank=True)
    profile_image = models.ImageField(
        upload_to='provider_profiles/',
        blank=True,
        null=True
    )
    verification_status = models.CharField(
        max_length=20,
        choices=VERIFICATION_STATUS,
        default='pending'
    )

    def __str__(self):
        return self.user.username



class ProviderAvailability(models.Model):

    DAYS_OF_WEEK = [
        ('Monday', 'Monday'),
        ('Tuesday', 'Tuesday'),
        ('Wednesday', 'Wednesday'),
        ('Thursday', 'Thursday'),
        ('Friday', 'Friday'),
        ('Saturday', 'Saturday'),
        ('Sunday', 'Sunday'),
    ]

    provider = models.ForeignKey(
        ProviderProfile,
        on_delete=models.CASCADE,
        related_name='availability'
    )

    day = models.CharField(
        max_length=10,
        choices=DAYS_OF_WEEK
    )

    start_time = models.TimeField()
    end_time = models.TimeField()

    is_available = models.BooleanField(default=True)

    class Meta:
        unique_together = ('provider', 'day')

    def __str__(self):
        return f"{self.provider.user.username} - {self.day}"

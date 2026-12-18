
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from services.models import Service
from .forms import BookingForm, ReviewForm
from .models import Booking, Payment, Review, Notification
from accounts.models import ProviderProfile
from django.views.decorators.http import require_POST
from accounts.models import ProviderAvailability


@login_required
def create_booking(request, service_id):

    service = get_object_or_404(
        Service,
        id=service_id,
        is_available=True
    )

    # Prevent providers from booking their own services
    if service.provider.user == request.user:
        messages.error(
            request,
            "You cannot book your own service."
        )

        form = BookingForm()

        return render(
            request,
            'bookings/create_booking.html',
            {
                'form': form,
                'service': service,
            }
        )

    if request.method == 'POST':
        form = BookingForm(request.POST)

        if form.is_valid():

            booking_date = form.cleaned_data['booking_date']
            booking_time = form.cleaned_data['booking_time']

            # Check provider's working schedule
            selected_day = booking_date.strftime('%A')

            provider_available = ProviderAvailability.objects.filter(
                provider=service.provider,
                day=selected_day,
                is_available=True,
                start_time__lte=booking_time,
                end_time__gt=booking_time
            ).exists()

            if not provider_available:
                messages.error(
                    request,
                    "This provider is not available "
                    "on the selected date or time."
                )

            else:
                # Check whether the provider is already booked
                existing_booking = Booking.objects.filter(
                    service__provider=service.provider,
                    booking_date=booking_date,
                    booking_time=booking_time,
                    status__in=[
                        'pending',
                        'accepted',
                        'confirmed',
                        'in_progress',
                    ]
                ).exists()

                if existing_booking:
                    messages.error(
                        request,
                        "This provider is already booked "
                        "for the selected date and time."
                    )

                else:
                    booking = form.save(commit=False)
                    booking.customer = request.user
                    booking.service = service
                    booking.save()

                    messages.success(
                        request,
                        "Your booking request was submitted successfully!"
                    )

                    return redirect('home')

    else:
        form = BookingForm()

    return render(request, 'bookings/create_booking.html', {
        'form': form,
        'service': service,
    })

@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(
        customer=request.user
    ).select_related('service', 'service__category', 'service__provider')

    return render(request, 'bookings/my_bookings.html', {
        'bookings': bookings
    })


@login_required
@require_POST
def cancel_booking(request, booking_id):

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        customer=request.user
    )

    if booking.status == 'pending':

        booking.status = 'cancelled'
        booking.save(update_fields=['status'])

        # Notify the provider
        Notification.objects.create(
            recipient=booking.service.provider.user,
            message=(
                f"Booking #{booking.id} for "
                f"{booking.service.name} has been cancelled "
                f"by the customer."
            )
        )

        messages.success(
            request,
            "Your booking has been cancelled successfully."
        )

    else:
        messages.error(
            request,
            "Only pending bookings can be cancelled."
        )

    return redirect('my_bookings')

@login_required
def provider_bookings(request):

    provider = ProviderProfile.objects.filter(
        user=request.user
    ).first()

    if provider is None:
        messages.error(
            request,
            "Access denied. Only providers can view provider bookings."
        )
        return redirect('home')

    bookings = Booking.objects.filter(
        service__provider=provider
    ).select_related(
        'customer',
        'service',
        'service__category'
    ).order_by('-created_at')

    return render(
        request,
        'bookings/provider_bookings.html',
        {
            'bookings': bookings
        }
    )



@login_required
@require_POST
def update_booking_status(request, booking_id):
    booking = get_object_or_404(
        Booking,
        id=booking_id,
        service__provider__user=request.user
    )

    new_status = request.POST.get('status')

    allowed_transitions = {
        'pending': ['accepted', 'rejected'],
        'accepted': ['in_progress'],
        'in_progress': ['completed'],
    }

    if new_status in allowed_transitions.get(booking.status, []):
        booking.status = new_status
        booking.save(update_fields=['status'])

        # Create notification for the customer
        Notification.objects.create(
            recipient=booking.customer,
            message=(
                f"Your booking #{booking.id} for "
                f"{booking.service.name} has been "
                f"{booking.get_status_display().lower()}."
            )
        )

        messages.success(
            request,
            f"Booking #{booking.id} status updated to "
            f"{booking.get_status_display()}."
        )
    else:
        messages.error(request, "Invalid booking status update.")

    return redirect('provider_bookings')


@login_required
def make_payment(request, booking_id):

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        customer=request.user
    )

    if booking.status not in ['accepted', 'in_progress', 'completed']:
        messages.error(
            request,
            "Payment is available only for accepted bookings."
        )
        return redirect('my_bookings')

    payment, created = Payment.objects.get_or_create(
        booking=booking,
        defaults={
            'amount': booking.service.price
        }
    )

    return render(request, 'bookings/payment.html', {
        'booking': booking,
        'payment': payment
    })




@login_required
@require_POST
def process_payment(request, booking_id):

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        customer=request.user
    )

    if booking.status not in ['accepted', 'in_progress', 'completed']:
        messages.error(request, "Payment is not available for this booking.")
        return redirect('my_bookings')

    payment = get_object_or_404(
        Payment,
        booking=booking
    )

    if payment.payment_status == 'paid':
        messages.info(request, "This booking has already been paid.")
        return redirect('make_payment', booking_id=booking.id)

    payment_method = request.POST.get('payment_method')

    if payment_method not in ['cash', 'online']:
        messages.error(request, "Please select a valid payment method.")
        return redirect('make_payment', booking_id=booking.id)

    payment.payment_method = payment_method

    if payment_method == 'cash':
        payment.payment_status = 'pending'
        payment.save()

        messages.success(
            request,
            "Cash payment selected. Please pay the provider after the service."
        )

    else:
        # Demo payment only. No real money is transferred.
        payment.payment_status = 'paid'
        payment.transaction_id = f"DEMO-{booking.id}"
        payment.save()

        messages.success(
            request,
            "Demo online payment successful!"
        )

    return redirect('make_payment', booking_id=booking.id)



@login_required
def add_review(request, booking_id):

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        customer=request.user
    )

    if booking.status != 'completed':
        messages.error(
            request,
            "You can review only completed bookings."
        )
        return redirect('my_bookings')

    if Review.objects.filter(booking=booking).exists():
        messages.info(
            request,
            "You have already reviewed this booking."
        )
        return redirect('my_bookings')

    if request.method == 'POST':
        form = ReviewForm(request.POST)

        if form.is_valid():
            review = form.save(commit=False)
            review.booking = booking
            review.customer = request.user
            review.service = booking.service
            review.save()

            messages.success(
                request,
                "Your review has been submitted successfully!"
            )

            return redirect('my_bookings')

    else:
        form = ReviewForm()

    return render(
        request,
        'bookings/add_review.html',
        {
            'form': form,
            'booking': booking
        }
    )


@login_required
def my_notifications(request):
    notifications = Notification.objects.filter(
        recipient=request.user
    ).order_by('-created_at')

    return render(
        request,
        'bookings/my_notifications.html',
        {'notifications': notifications}
    )


@login_required
@require_POST
def mark_notification_read(request, notification_id):
    notification = get_object_or_404(
        Notification,
        id=notification_id,
        recipient=request.user
    )

    notification.is_read = True
    notification.save(update_fields=['is_read'])

    messages.success(request, "Notification marked as read.")

    return redirect('my_notifications')



@login_required
def provider_earnings(request):
    provider = get_object_or_404(
        ProviderProfile,
        user=request.user
    )

    completed_bookings = Booking.objects.filter(
        service__provider=provider,
        status='completed'
    ).select_related(
        'customer',
        'service'
    ).order_by('-created_at')

    total_bookings = completed_bookings.count()

    total_earnings = sum(
        booking.service.price
        for booking in completed_bookings
    )

    return render(
        request,
        'bookings/provider_earnings.html',
        {
            'completed_bookings': completed_bookings,
            'total_bookings': total_bookings,
            'total_earnings': total_earnings,
        }
    )

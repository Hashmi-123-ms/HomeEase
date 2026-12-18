
from django.shortcuts import render
from django.contrib.auth.models import User
from django.contrib import messages
from django.db import transaction, IntegrityError
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from services.models import Service
from bookings.models import Booking
from .models import (
    CustomerProfile,
    ProviderProfile,
    ProviderAvailability
)
from .forms import (
    CustomerRegistrationForm,
    ProviderRegistrationForm,
    ProviderProfileUpdateForm,
    ProviderAvailabilityForm
)


def customer_register(request):
    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST, request.FILES)

        if form.is_valid():
            username = form.cleaned_data['username']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']

            if User.objects.filter(username=username).exists():
                form.add_error('username', 'Username already exists.')

            elif User.objects.filter(email=email).exists():
                form.add_error('email', 'Email already registered.')

            else:
                with transaction.atomic():
                    user = User.objects.create_user(
                        username=username,
                        email=email,
                        password=password
                    )

                    profile = form.save(commit=False)
                    profile.user = user
                    profile.save()

                return render(request, 'accounts/customer_register.html', {
                    'form': CustomerRegistrationForm(),
                    'success': 'Customer registration successful!'
                })

    else:
        form = CustomerRegistrationForm()

    return render(request, 'accounts/customer_register.html', {
        'form': form
    })


def provider_register(request):
    if request.method == 'POST':
        form = ProviderRegistrationForm(request.POST, request.FILES)

        if form.is_valid():
            username = form.cleaned_data['username']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']

            if User.objects.filter(username=username).exists():
                form.add_error('username', 'Username already exists.')

            elif User.objects.filter(email=email).exists():
                form.add_error('email', 'Email already registered.')

            else:
                with transaction.atomic():
                    user = User.objects.create_user(
                        username=username,
                        email=email,
                        password=password
                    )

                    profile = form.save(commit=False)
                    profile.user = user
                    profile.save()

                return render(request, 'accounts/provider_register.html', {
                    'form': ProviderRegistrationForm(),
                    'success': 'Provider registration successful! Await admin approval.'
                })

    else:
        form = ProviderRegistrationForm()

    return render(request, 'accounts/provider_register.html', {
        'form': form
    })



def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('home')

        return render(request, 'accounts/login.html', {
            'error': 'Invalid username or password.'
        })

    return render(request, 'accounts/login.html')


def user_logout(request):
    logout(request)
    return redirect('login')




def home(request):
    return render(request, 'accounts/home.html')


@login_required
def provider_profile(request):
    provider = ProviderProfile.objects.filter(user=request.user).first()

    if provider is None:
        messages.error(request, "Provider profile not found.")
        return redirect('home')

    return render(request, 'accounts/provider_profile.html', {
        'provider': provider
    })




@login_required
def edit_provider_profile(request):
    provider = ProviderProfile.objects.filter(user=request.user).first()

    if provider is None:
        messages.error(request, "Provider profile not found.")
        return redirect('home')

    if request.method == 'POST':
        form = ProviderProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=provider
        )

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Your profile has been updated successfully!"
            )
            return redirect('provider_profile')

    else:
        form = ProviderProfileUpdateForm(instance=provider)

    return render(request, 'accounts/edit_provider_profile.html', {
        'form': form,
        'provider': provider
    })




@login_required
def manage_availability(request):
    provider = ProviderProfile.objects.filter(user=request.user).first()

    if provider is None:
        messages.error(request, "Provider profile not found.")
        return redirect('home')

    if request.method == 'POST':
        form = ProviderAvailabilityForm(request.POST)

        if form.is_valid():
            availability = form.save(commit=False)
            availability.provider = provider

            try:
                availability.save()

                messages.success(
                    request,
                    "Your availability has been added successfully!"
                )

                return redirect('manage_availability')

            except IntegrityError:
                messages.error(
                    request,
                    "You have already added a schedule for this day."
                )

    else:
        form = ProviderAvailabilityForm()

    availabilities = ProviderAvailability.objects.filter(
        provider=provider
    ).order_by('day')

    return render(request, 'accounts/manage_availability.html', {
        'form': form,
        'availabilities': availabilities
    })


@login_required
def delete_availability(request, availability_id):

    if request.method == 'POST':

        provider = ProviderProfile.objects.filter(
            user=request.user
        ).first()

        if provider is None:
            messages.error(request, "Provider profile not found.")
            return redirect('home')

        availability = ProviderAvailability.objects.filter(
            id=availability_id,
            provider=provider
        ).first()

        if availability:
            availability.delete()
            messages.success(
                request,
                "Availability deleted successfully!"
            )
        else:
            messages.error(
                request,
                "Availability not found."
            )

    return redirect('manage_availability')



@staff_member_required
def admin_dashboard(request):

    total_customers = CustomerProfile.objects.count()

    total_providers = ProviderProfile.objects.count()

    total_services = Service.objects.count()

    total_bookings = Booking.objects.count()

    pending_providers = ProviderProfile.objects.filter(
        verification_status='pending'
    ).count()

    pending_bookings = Booking.objects.filter(
        status='pending'
    ).count()

    completed_bookings = Booking.objects.filter(
        status='completed'
    ).count()

    rejected_bookings = Booking.objects.filter(
        status='rejected'
    ).count()

    context = {
        'total_customers': total_customers,
        'total_providers': total_providers,
        'total_services': total_services,
        'total_bookings': total_bookings,
        'pending_providers': pending_providers,
        'pending_bookings': pending_bookings,
        'completed_bookings': completed_bookings,
        'rejected_bookings': rejected_bookings,
    }

    return render(
        request,
        'accounts/admin_dashboard.html',
        context
    )

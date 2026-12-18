from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from accounts.models import ProviderProfile
from .models import Service, ServiceCategory
from .forms import ServiceForm


@login_required
def add_service(request):

    provider = ProviderProfile.objects.filter(
        user=request.user
    ).first()

    if provider is None:
        messages.error(request, "Provider profile not found.")
        return redirect('home')

    if provider.verification_status != 'approved':
        messages.error(
            request,
            "Your provider account is not approved yet."
        )
        return redirect('home')

    if request.method == 'POST':
        form = ServiceForm(request.POST, request.FILES)

        if form.is_valid():
            service = form.save(commit=False)
            service.provider = provider
            service.save()

            messages.success(request, "Service added successfully!")
            return redirect('my_services')

    else:
        form = ServiceForm()

    return render(request, 'services/add_service.html', {
        'form': form
    })


@login_required
def my_services(request):

    provider = ProviderProfile.objects.filter(
        user=request.user
    ).first()

    if provider is None:
        messages.error(request, "Provider profile not found.")
        return redirect('home')

    services = Service.objects.filter(provider=provider)

    return render(request, 'services/my_services.html', {
        'services': services
    })



def service_list(request):

    services = Service.objects.filter(
        is_available=True
    ).select_related('category', 'provider')

    categories = ServiceCategory.objects.all()

    # Search by service name
    search_query = request.GET.get('search', '')

    if search_query:
        services = services.filter(
            name__icontains=search_query
        )

    # Filter by category
    category_id = request.GET.get('category')

    if category_id:
        services = services.filter(category_id=category_id)

    # Filter by minimum price
    min_price = request.GET.get('min_price')

    if min_price:
        services = services.filter(price__gte=min_price)

    # Filter by maximum price
    max_price = request.GET.get('max_price')

    if max_price:
        services = services.filter(price__lte=max_price)

    return render(request, 'services/service_list.html', {
        'services': services,
        'categories': categories,
        'search_query': search_query,
        'selected_category': category_id,
        'min_price': min_price,
        'max_price': max_price,
    })


def service_detail(request, service_id):

    service = get_object_or_404(
        Service,
        id=service_id,
        is_available=True
    )

    reviews = service.reviews.select_related(
        'customer'
    ).order_by('-created_at')

    return render(request, 'services/service_detail.html', {
        'service': service,
        'reviews': reviews
    })
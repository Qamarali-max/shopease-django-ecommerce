from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Sum, Count, F
from django.shortcuts import render, redirect
from django.utils import timezone
from datetime import timedelta

from products.models import Product, Category
from orders.models import Order
from accounts.models import User
from .forms import ContactForm, NewsletterForm


def home_view(request):
    featured_products = Product.objects.filter(is_active=True, is_featured=True)[:8]
    new_arrivals = Product.objects.filter(is_active=True, is_new_arrival=True)[:8]
    best_sellers = Product.objects.filter(is_active=True, is_best_seller=True)[:8]
    categories = Category.objects.filter(is_active=True)[:7]

    if not featured_products:
        featured_products = Product.objects.filter(is_active=True)[:8]
    if not new_arrivals:
        new_arrivals = Product.objects.filter(is_active=True).order_by("-created_at")[:8]
    if not best_sellers:
        best_sellers = Product.objects.filter(is_active=True).order_by("-sales_count")[:8]

    newsletter_form = NewsletterForm()
    context = {
        "featured_products": featured_products,
        "new_arrivals": new_arrivals,
        "best_sellers": best_sellers,
        "categories": categories,
        "newsletter_form": newsletter_form,
    }
    return render(request, "core/home.html", context)


def contact_view(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thanks for reaching out! We'll get back to you soon.")
            return redirect("core:contact")
    else:
        form = ContactForm()
    return render(request, "core/contact.html", {"form": form})


def newsletter_subscribe_view(request):
    if request.method == "POST":
        form = NewsletterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "You're subscribed to our newsletter!")
        else:
            messages.error(request, "Please enter a valid email address.")
    return redirect(request.META.get("HTTP_REFERER", "core:home"))


def is_staff_user(user):
    return user.is_authenticated and user.is_staff


@login_required
@user_passes_test(is_staff_user)
def admin_dashboard_view(request):
    total_users = User.objects.count()
    total_products = Product.objects.count()
    total_orders = Order.objects.count()
    revenue = Order.objects.filter(is_paid=True).aggregate(total=Sum("total_amount"))["total"] or 0

    recent_orders = Order.objects.select_related("user").order_by("-created_at")[:10]
    low_stock_products = Product.objects.filter(stock__lte=F("low_stock_threshold")).order_by("stock")[:10]

    thirty_days_ago = timezone.now() - timedelta(days=30)
    sales_by_day = (
        Order.objects.filter(created_at__gte=thirty_days_ago, is_paid=True)
        .extra(select={"day": "date(created_at)"})
        .values("day")
        .annotate(total=Sum("total_amount"), count=Count("id"))
        .order_by("day")
    )

    context = {
        "total_users": total_users,
        "total_products": total_products,
        "total_orders": total_orders,
        "revenue": revenue,
        "recent_orders": recent_orders,
        "low_stock_products": low_stock_products,
        "sales_by_day": list(sales_by_day),
    }
    return render(request, "core/admin_dashboard.html", context)

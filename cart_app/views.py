from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

from .models import Cart, CartItem
from products.models import Product, Coupon
from django.utils import timezone


@login_required
def cart_detail_view(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    items = cart.items.select_related("product").all()
    coupon_code = request.session.get("coupon_code")
    discount_amount = 0
    coupon = None
    if coupon_code:
        coupon = Coupon.objects.filter(code=coupon_code, active=True,
                                        valid_from__lte=timezone.now(), valid_to__gte=timezone.now()).first()
        if coupon and cart.subtotal >= coupon.min_order_amount:
            discount_amount = round(cart.subtotal * coupon.discount_percent / 100, 2)
        else:
            coupon = None
    total = cart.subtotal - discount_amount
    return render(request, "cart_app/cart_detail.html", {
        "cart": cart, "items": items, "coupon": coupon, "discount_amount": discount_amount, "total": total,
    })


@login_required
def cart_add_view(request, slug):
    product = get_object_or_404(Product, slug=slug)
    cart, _ = Cart.objects.get_or_create(user=request.user)
    quantity = int(request.POST.get("quantity", 1)) if request.method == "POST" else 1
    item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        item.quantity += quantity
    else:
        item.quantity = quantity
    item.quantity = min(item.quantity, product.stock or 1)
    item.save()
    messages.success(request, f"{product.name} added to your cart.")
    return redirect(request.META.get("HTTP_REFERER", "products:product_list"))


@login_required
def cart_update_view(request, pk):
    item = get_object_or_404(CartItem, pk=pk, cart__user=request.user)
    if request.method == "POST":
        quantity = int(request.POST.get("quantity", 1))
        if quantity <= 0:
            item.delete()
            messages.info(request, "Item removed from cart.")
        else:
            item.quantity = min(quantity, item.product.stock)
            item.save()
    return redirect("cart_app:cart_detail")


@login_required
def cart_remove_view(request, pk):
    item = get_object_or_404(CartItem, pk=pk, cart__user=request.user)
    item.delete()
    messages.info(request, "Item removed from cart.")
    return redirect("cart_app:cart_detail")


@login_required
def apply_coupon_view(request):
    if request.method == "POST":
        code = request.POST.get("coupon_code", "").strip().upper()
        coupon = Coupon.objects.filter(code=code, active=True,
                                        valid_from__lte=timezone.now(), valid_to__gte=timezone.now()).first()
        if coupon:
            request.session["coupon_code"] = code
            messages.success(request, f"Coupon '{code}' applied!")
        else:
            messages.error(request, "Invalid or expired coupon code.")
    return redirect("cart_app:cart_detail")


@login_required
def remove_coupon_view(request):
    request.session.pop("coupon_code", None)
    messages.info(request, "Coupon removed.")
    return redirect("cart_app:cart_detail")

import uuid
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from .forms import CheckoutForm
from .models import Order, OrderItem, Payment
from cart_app.models import Cart
from products.models import Coupon, Product


@login_required
def checkout_view(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    items = cart.items.select_related("product").all()
    if not items:
        messages.warning(request, "Your cart is empty. Add some products before checking out.")
        return redirect("products:product_list")

    coupon_code = request.session.get("coupon_code")
    discount_amount = 0
    coupon = None
    if coupon_code:
        coupon = Coupon.objects.filter(code=coupon_code, active=True,
                                        valid_from__lte=timezone.now(), valid_to__gte=timezone.now()).first()
        if coupon and cart.subtotal >= coupon.min_order_amount:
            discount_amount = round(cart.subtotal * coupon.discount_percent / 100, 2)

    shipping_fee = 0 if cart.subtotal >= 999 else 49
    total = cart.subtotal - discount_amount + shipping_fee

    default_address = request.user.addresses.filter(is_default=True).first()
    initial = {}
    if default_address:
        initial = {
            "full_name": default_address.full_name, "phone_number": default_address.phone_number,
            "address_line": default_address.address_line, "city": default_address.city,
            "state": default_address.state, "zip_code": default_address.zip_code,
            "country": default_address.country,
        }
    initial["email"] = request.user.email

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            for item in items:
                if item.quantity > item.product.stock:
                    messages.error(request, f"Sorry, only {item.product.stock} units of {item.product.name} are in stock.")
                    return redirect("cart_app:cart_detail")

            with transaction.atomic():
                order = form.save(commit=False)
                order.user = request.user
                order.subtotal = cart.subtotal
                order.discount_amount = discount_amount
                order.shipping_fee = shipping_fee
                order.total_amount = total
                order.coupon_code = coupon.code if coupon else ""
                order.save()

                for item in items:
                    OrderItem.objects.create(
                        order=order, product=item.product, product_name=item.product.name,
                        price=item.product.discounted_price, quantity=item.quantity,
                    )
                    Product.objects.filter(pk=item.product.pk).update(
                        stock=item.product.stock - item.quantity,
                        sales_count=item.product.sales_count + item.quantity,
                    )

                is_paid = order.payment_method != "cod"
                Payment.objects.create(
                    order=order, method=order.payment_method,
                    transaction_id=f"TXN{uuid.uuid4().hex[:12].upper()}",
                    amount=total, status="success" if is_paid else "pending",
                )
                order.is_paid = is_paid
                order.status = "confirmed" if is_paid else "pending"
                order.save()

                items.delete()
                request.session.pop("coupon_code", None)

            messages.success(request, f"Order {order.order_number} placed successfully!")
            return redirect("orders:order_success", order_number=order.order_number)
    else:
        form = CheckoutForm(initial=initial)

    return render(request, "orders/checkout.html", {
        "form": form, "items": items, "cart": cart, "coupon": coupon,
        "discount_amount": discount_amount, "shipping_fee": shipping_fee, "total": total,
    })


@login_required
def order_success_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    return render(request, "orders/order_success.html", {"order": order})


@login_required
def order_list_view(request):
    orders = Order.objects.filter(user=request.user).prefetch_related("items")
    return render(request, "orders/order_list.html", {"orders": orders})


@login_required
def order_detail_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    return render(request, "orders/order_detail.html", {"order": order})


@login_required
def order_cancel_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    if order.can_cancel:
        order.status = "cancelled"
        order.save()
        for item in order.items.all():
            if item.product:
                Product.objects.filter(pk=item.product.pk).update(stock=item.product.stock + item.quantity)
        messages.success(request, f"Order {order.order_number} has been cancelled.")
    else:
        messages.error(request, "This order can no longer be cancelled.")
    return redirect("orders:order_detail", order_number=order.order_number)


@login_required
def order_invoice_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    return render(request, "orders/invoice.html", {"order": order})

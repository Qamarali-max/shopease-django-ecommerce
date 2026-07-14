def cart_summary(request):
    if request.user.is_authenticated:
        cart = getattr(request.user, "cart", None)
        if cart:
            return {"cart_item_count": cart.total_items}
    return {"cart_item_count": 0}

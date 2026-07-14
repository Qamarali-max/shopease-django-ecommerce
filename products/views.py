from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404

from .models import Product, Category, Brand, Review, WishlistItem, RecentlyViewed
from .forms import ReviewForm, ProductSearchForm
from cart_app.models import CartItem, Cart


def product_list_view(request):
    products = Product.objects.filter(is_active=True).select_related("category", "brand")

    q = request.GET.get("q", "")
    category_slug = request.GET.get("category")
    brand_slug = request.GET.get("brand")
    min_price = request.GET.get("min_price")
    max_price = request.GET.get("max_price")
    sort = request.GET.get("sort", "newest")

    if q:
        products = products.filter(
            Q(name__icontains=q) | Q(description__icontains=q) |
            Q(category__name__icontains=q) | Q(brand__name__icontains=q)
        )
    if category_slug:
        products = products.filter(category__slug=category_slug)
    if brand_slug:
        products = products.filter(brand__slug=brand_slug)
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)

    if sort == "price_asc":
        products = products.order_by("price")
    elif sort == "price_desc":
        products = products.order_by("-price")
    elif sort == "popularity":
        products = products.order_by("-sales_count")
    else:
        products = products.order_by("-created_at")

    paginator = Paginator(products, 12)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "categories": Category.objects.filter(is_active=True),
        "brands": Brand.objects.all(),
        "search_form": ProductSearchForm(initial={"q": q}),
        "current_sort": sort,
        "query": q,
    }
    return render(request, "products/product_list.html", context)


def category_detail_view(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    products = Product.objects.filter(category=category, is_active=True)
    sort = request.GET.get("sort", "newest")
    if sort == "price_asc":
        products = products.order_by("price")
    elif sort == "price_desc":
        products = products.order_by("-price")
    else:
        products = products.order_by("-created_at")
    paginator = Paginator(products, 12)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "products/category_detail.html", {"category": category, "page_obj": page_obj})


def product_detail_view(request, slug):
    product = get_object_or_404(Product.objects.select_related("category", "brand"), slug=slug, is_active=True)
    Product.objects.filter(pk=product.pk).update(views_count=product.views_count + 1)

    reviews = product.reviews.select_related("user").all()
    similar_products = Product.objects.filter(category=product.category, is_active=True).exclude(pk=product.pk)[:4]

    user_review = None
    review_form = None
    in_wishlist = False
    if request.user.is_authenticated:
        user_review = reviews.filter(user=request.user).first()
        review_form = ReviewForm(instance=user_review)
        in_wishlist = WishlistItem.objects.filter(user=request.user, product=product).exists()
        RecentlyViewed.objects.update_or_create(user=request.user, product=product)

    recently_viewed = []
    if request.user.is_authenticated:
        recently_viewed = Product.objects.filter(
            recentlyviewed__user=request.user
        ).exclude(pk=product.pk).order_by("-recentlyviewed__viewed_at")[:4]

    context = {
        "product": product,
        "reviews": reviews,
        "similar_products": similar_products,
        "review_form": review_form,
        "user_review": user_review,
        "in_wishlist": in_wishlist,
        "recently_viewed": recently_viewed,
    }
    return render(request, "products/product_detail.html", context)


@login_required
def submit_review_view(request, slug):
    product = get_object_or_404(Product, slug=slug)
    existing = Review.objects.filter(product=product, user=request.user).first()
    if request.method == "POST":
        form = ReviewForm(request.POST, instance=existing)
        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            review.user = request.user
            review.save()
            messages.success(request, "Your review has been submitted.")
    return redirect("products:product_detail", slug=slug)


@login_required
def delete_review_view(request, pk):
    review = get_object_or_404(Review, pk=pk, user=request.user)
    slug = review.product.slug
    review.delete()
    messages.info(request, "Review deleted.")
    return redirect("products:product_detail", slug=slug)


@login_required
def wishlist_view(request):
    items = WishlistItem.objects.filter(user=request.user).select_related("product")
    return render(request, "products/wishlist.html", {"items": items})


@login_required
def wishlist_add_view(request, slug):
    product = get_object_or_404(Product, slug=slug)
    obj, created = WishlistItem.objects.get_or_create(user=request.user, product=product)
    if created:
        messages.success(request, f"{product.name} added to your wishlist.")
    else:
        messages.info(request, f"{product.name} is already in your wishlist.")
    return redirect(request.META.get("HTTP_REFERER", "products:wishlist"))


@login_required
def wishlist_remove_view(request, pk):
    item = get_object_or_404(WishlistItem, pk=pk, user=request.user)
    item.delete()
    messages.info(request, "Removed from wishlist.")
    return redirect("products:wishlist")


@login_required
def wishlist_move_to_cart_view(request, pk):
    item = get_object_or_404(WishlistItem, pk=pk, user=request.user)
    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=item.product)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    item.delete()
    messages.success(request, f"{item.product.name} moved to cart.")
    return redirect("products:wishlist")

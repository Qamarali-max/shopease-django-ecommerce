from django.urls import path
from . import views

app_name = "cart_app"

urlpatterns = [
    path("", views.cart_detail_view, name="cart_detail"),
    path("add/<slug:slug>/", views.cart_add_view, name="cart_add"),
    path("update/<int:pk>/", views.cart_update_view, name="cart_update"),
    path("remove/<int:pk>/", views.cart_remove_view, name="cart_remove"),
    path("coupon/apply/", views.apply_coupon_view, name="apply_coupon"),
    path("coupon/remove/", views.remove_coupon_view, name="remove_coupon"),
]

from django.urls import path
from . import views

app_name = "orders"

urlpatterns = [
    path("checkout/", views.checkout_view, name="checkout"),
    path("success/<str:order_number>/", views.order_success_view, name="order_success"),
    path("", views.order_list_view, name="order_list"),
    path("<str:order_number>/", views.order_detail_view, name="order_detail"),
    path("<str:order_number>/cancel/", views.order_cancel_view, name="order_cancel"),
    path("<str:order_number>/invoice/", views.order_invoice_view, name="order_invoice"),
]

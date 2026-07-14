from django.urls import path
from . import views

app_name = "products"

urlpatterns = [
    path("", views.product_list_view, name="product_list"),
    path("category/<slug:slug>/", views.category_detail_view, name="category_detail"),
    path("wishlist/", views.wishlist_view, name="wishlist"),
    path("wishlist/add/<slug:slug>/", views.wishlist_add_view, name="wishlist_add"),
    path("wishlist/remove/<int:pk>/", views.wishlist_remove_view, name="wishlist_remove"),
    path("wishlist/move-to-cart/<int:pk>/", views.wishlist_move_to_cart_view, name="wishlist_move_to_cart"),
    path("review/delete/<int:pk>/", views.delete_review_view, name="delete_review"),
    path("<slug:slug>/review/", views.submit_review_view, name="submit_review"),
    path("<slug:slug>/", views.product_detail_view, name="product_detail"),
]

from django.urls import path
from . import views


# =========================================================
# MAIN URL CONFIGURATION
# =========================================================

urlpatterns = [

    # -----------------------------------------------------
    # 01. Main pages
    # -----------------------------------------------------

    path('', views.index, name='home'),
    path('catalog/', views.catalog, name='catalog'),


    # -----------------------------------------------------
    # 02. Product pages
    # -----------------------------------------------------

    path(
        'product/<slug:slug>/',
        views.product_detail,
        name='product_detail'
    ),


    # -----------------------------------------------------
    # 03. Shopping cart
    # -----------------------------------------------------

    path('cart/', views.cart, name='cart'),

    path(
        'cart/add/<int:product_id>/',
        views.add_to_cart,
        name='add_to_cart'
    ),

    path(
        'cart/update/<int:product_id>/',
        views.update_cart,
        name='update_cart'
    ),

    path(
        'cart/remove/<int:product_id>/',
        views.remove_from_cart,
        name='remove_from_cart'
    ),


    # -----------------------------------------------------
    # 04. Checkout
    # -----------------------------------------------------

    path('checkout/', views.checkout, name='checkout'),
    path("order/success/", views.order_success, name="order_success"),
]

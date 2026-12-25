
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    # Shopping Cart
    path('add-to-cart/<int:product_id>/',
         views.add_to_cart, name='add_to_cart'),

    path('cart/', views.cart, name='cart'),

    path('remove-from-cart/<int:product_id>/',
         views.remove_from_cart, name='remove_from_cart'),

    # User Authentication
    path('register/', views.register, name='register'),

    path('login/', views.login_view, name='login'),

    path('logout/', views.logout_view, name='logout'),

    path('checkout/', views.checkout, name='checkout'),

    path('orders/', views.order_history, name='order_history'),

    path('product/<int:product_id>/', views.product_detail, name='product_detail'),

    path('increase/<int:product_id>/', views.increase_quantity, name='increase_quantity'),

    path('decrease/<int:product_id>/', views.decrease_quantity, name='decrease_quantity'),
]

from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views

urlpatterns = [
    # Authentication URLs
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', LogoutView.as_view(next_page='product_list'), name='logout'),
    
    # Product URLs
    path('', views.product_list, name='product_list'),
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),
    
    # Cart URLs
    path('cart/', views.cart, name='cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:cart_item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/update/<int:cart_item_id>/', views.update_cart_quantity, name='update_cart_quantity'),
    
    # Order URLs
    path('checkout/', views.checkout, name='checkout'),
    path('order/success/<int:order_id>/', views.order_success, name='order_success'),
    path('orders/', views.order_history, name='order_history'),
    path('orders/<int:order_id>/', views.order_detail, name='order_detail'),
  
    
    # Admin Dashboard 
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/products/', views.admin_products, name='admin_products'),
    path('dashboard/products/add/', views.add_product, name='add_product'),
    path('dashboard/products/edit/<int:product_id>/', views.edit_product, name='edit_product'),
    path('dashboard/products/delete/<int:product_id>/', views.delete_product, name='delete_product'),
    path('dashboard/orders/', views.admin_orders, name='admin_orders'),
    path('dashboard/orders/update-status/<int:order_id>/', views.update_order_status, name='update_order_status'),
    path('dashboard/orders/update-payment/<int:order_id>/', views.update_payment_status, name='update_payment_status'),
    
    
    path('debug/session/', views.debug_session, name='debug_session'),
    path('debug/database/', views.debug_database, name='debug_database'),
    
path('cart/', views.cart, name='cart'),
path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
path('cart/remove/<int:cart_item_id>/', views.remove_from_cart, name='remove_from_cart'),
path('cart/update/<int:cart_item_id>/', views.update_cart_quantity, name='update_cart_quantity'),

# Checkout URLs
path('checkout/', views.checkout, name='checkout'),
path('order/success/<int:order_id>/', views.order_success, name='order_success'),
]
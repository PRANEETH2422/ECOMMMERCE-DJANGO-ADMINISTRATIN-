from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Sum, Count
from django.http import HttpResponseForbidden
from .models import Product, Order, OrderItem, Cart, Category
from .forms import UserRegistrationForm, ProductForm, OrderStatusForm


def is_admin(user):
    return user.is_staff


def register(request):
   
    if request.user.is_authenticated:
        return redirect('product_list')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful! Welcome to our store.')
            return redirect('product_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'store/register.html', {'form': form})

def user_login(request):
    
    if request.user.is_authenticated:
        return redirect('product_list')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        request.session['username'] = username
        request.session.save()
        print("USERNAME",request.session["username"])
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {username}!')
            
            
            next_page = request.GET.get('next', 'product_list')
            return redirect(next_page)
        else:
            messages.error(request, 'Invalid username or password. Please try again.')
    
    return render(request, 'store/login.html')

@login_required
def user_logout(request):
    
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('product_list')
    logout(request)
    Session.objects.filter(session_key=request.session.session_key).delete()
    return redirect('home')
    

def product_list(request):
   
    category_id = request.GET.get('category')
    products = Product.objects.all()
    
    if category_id:
        products = products.filter(category_id=category_id)
    
    categories = Category.objects.all()
    return render(request, 'store/product_list.html', {
        'products': products,
        'categories': categories
    })

def product_detail(request, product_id):
    """
    Display detailed view of a single product
    """
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'store/product_detail.html', {'product': product})


@login_required
def add_to_cart(request, product_id):
    
    product = get_object_or_404(Product, id=product_id)
    
    
    if product.stock_quantity <= 0:
        messages.error(request, 'Sorry, this product is out of stock.')
        return redirect('product_detail', product_id=product_id)
    
    
    cart_item, created = Cart.objects.get_or_create(
        user=request.user,
        product=product,
        defaults={'quantity': 1}
    )
    
    if not created:
        
        if cart_item.quantity + 1 > product.stock_quantity:
            messages.error(request, f'Only {product.stock_quantity} items available in stock.')
        else:
            cart_item.quantity += 1
            cart_item.save()
            messages.success(request, f'{product.name} added to cart!')
    else:
        messages.success(request, f'{product.name} added to cart!')
    
    
    return redirect('product_list')

@login_required
def cart(request):
    
    cart_items = Cart.objects.filter(user=request.user).select_related('product')
    total = sum(item.product.price * item.quantity for item in cart_items)
    
    return render(request, 'store/cart.html', {
        'cart_items': cart_items,
        'total': total
    })

@login_required
def remove_from_cart(request, cart_item_id):
   
    cart_item = get_object_or_404(Cart, id=cart_item_id, user=request.user)
    product_name = cart_item.product.name
    cart_item.delete()
    messages.success(request, f'{product_name} removed from cart!')
    return redirect('cart')

@login_required
def update_cart_quantity(request, cart_item_id):
   
    if request.method == 'POST':
        cart_item = get_object_or_404(Cart, id=cart_item_id, user=request.user)
        new_quantity = int(request.POST.get('quantity', 1))
        
        if new_quantity <= 0:
            cart_item.delete()
            messages.success(request, 'Item removed from cart!')
        elif new_quantity > cart_item.product.stock_quantity:
            messages.error(request, f'Only {cart_item.product.stock_quantity} items available in stock.')
        else:
            cart_item.quantity = new_quantity
            cart_item.save()
            messages.success(request, 'Cart updated!')
    
    return redirect('cart')


@login_required
def checkout(request):
    
    cart_items = Cart.objects.filter(user=request.user).select_related('product')
    
    
    if not cart_items:
        messages.error(request, 'Your cart is empty!')
        return redirect('cart')
    
   
    for item in cart_items:
        if item.quantity > item.product.stock_quantity:
            messages.error(request, f'Sorry, only {item.product.stock_quantity} {item.product.name} available in stock.')
            return redirect('cart')
    
    if request.method == 'POST':
        shipping_address = request.POST.get('shipping_address', '').strip()
        
        if not shipping_address:
            messages.error(request, 'Please provide a shipping address.')
            return render(request, 'store/checkout.html', {
                'cart_items': cart_items,
                'total': sum(item.product.price * item.quantity for item in cart_items)
            })
        
        
        total_amount = sum(item.product.price * item.quantity for item in cart_items)
        
       
        order = Order.objects.create(
            user=request.user,
            total_amount=total_amount,
            shipping_address=shipping_address
        )
        
       
        for cart_item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                quantity=cart_item.quantity,
                price=cart_item.product.price
            )
            
            
            cart_item.product.stock_quantity -= cart_item.quantity
            cart_item.product.save()
        
      
        cart_items.delete()
        
        messages.success(request, f'Order #{order.id} placed successfully!')
        return redirect('order_success', order_id=order.id)
    
   
    total = sum(item.product.price * item.quantity for item in cart_items)
    
    return render(request, 'store/checkout.html', {
        'cart_items': cart_items,
        'total': total
    })

@login_required
def order_success(request, order_id):
    """
    Display order confirmation page
    """
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'store/order_success.html', {'order': order})

@login_required
def order_history(request):
    """
    Display user's order history
    """
    orders = Order.objects.filter(user=request.user).select_related('user').prefetch_related('items').order_by('-created_at')
    return render(request, 'store/order_history.html', {'orders': orders})

@login_required
def order_detail(request, order_id):
    """
    Display detailed view of a specific order
    """
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'store/order_detail.html', {'order': order})

# Admin Views
@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    """
    Admin dashboard with statistics
    """
    # Basic counts
    total_orders = Order.objects.count()
    total_products = Product.objects.count()
    pending_orders = Order.objects.filter(status='pending').count()
    total_customers = Order.objects.values('user').distinct().count()
    
    # Revenue calculations
    total_revenue = Order.objects.filter(payment_status=True).aggregate(
        total=Sum('total_amount')
    )['total'] or 0
    
    
    status_breakdown = Order.objects.values('status').annotate(count=Count('id'))
    
   
    recent_orders = Order.objects.select_related('user').order_by('-created_at')[:10]
    
    
    low_stock_products = Product.objects.filter(stock_quantity__lte=5)[:5]
    
    context = {
        'total_orders': total_orders,
        'total_products': total_products,
        'pending_orders': pending_orders,
        'total_customers': total_customers,
        'total_revenue': total_revenue,
        'status_breakdown': status_breakdown,
        'recent_orders': recent_orders,
        'low_stock_products': low_stock_products,
    }
    return render(request, 'store/admin/dashboard.html', context)

@login_required
@user_passes_test(is_admin)
def admin_products(request):
    """
    Admin product management page
    """
    products = Product.objects.select_related('category').all().order_by('-created_at')
    return render(request, 'store/admin/product_list.html', {'products': products})

@login_required
@user_passes_test(is_admin)
def add_product(request):
    """
    Add new product (admin only)
    """
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, f'Product "{product.name}" added successfully!')
            return redirect('admin_products')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ProductForm()
    
    return render(request, 'store/admin/add_product.html', {'form': form})

@login_required
@user_passes_test(is_admin)
def edit_product(request, product_id):
    """
    Edit existing product (admin only)
    """
    product = get_object_or_404(Product, id=product_id)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            updated_product = form.save()
            messages.success(request, f'Product "{updated_product.name}" updated successfully!')
            return redirect('admin_products')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ProductForm(instance=product)
    
    return render(request, 'store/admin/edit_product.html', {
        'form': form,
        'product': product
    })

@login_required
@user_passes_test(is_admin)
def delete_product(request, product_id):
    """
    Delete product (admin only)
    """
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        product_name = product.name
        product.delete()
        messages.success(request, f'Product "{product_name}" deleted successfully!')
    
    return redirect('admin_products')

@login_required
@user_passes_test(is_admin)
def admin_orders(request):
    """
    Admin order management page
    """
    status_filter = request.GET.get('status')
    orders = Order.objects.select_related('user').all().order_by('-created_at')
    
    if status_filter:
        orders = orders.filter(status=status_filter)
    
    return render(request, 'store/admin/order_list.html', {'orders': orders})

@login_required
@user_passes_test(is_admin)
def update_order_status(request, order_id):
    """
    Update order status (admin only)
    """
    order = get_object_or_404(Order, id=order_id)
    
    if request.method == 'POST':
        form = OrderStatusForm(request.POST, instance=order)
        if form.is_valid():
            updated_order = form.save()
            
            
            if updated_order.status == 'delivered':
                updated_order.payment_status = True
                updated_order.save()
            
            messages.success(request, f'Order #{order.id} status updated to {updated_order.get_status_display()}!')
            return redirect('admin_orders')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = OrderStatusForm(instance=order)
    
    return render(request, 'store/admin/update_order_status.html', {
        'form': form,
        'order': order
    })

@login_required
@user_passes_test(is_admin)
def update_payment_status(request, order_id):
    """
    Update payment status (admin only)
    """
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id)
        payment_status = request.POST.get('payment_status') == 'true'
        order.payment_status = payment_status
        order.save()
        
        status_text = "paid" if payment_status else "unpaid"
        messages.success(request, f'Order #{order.id} marked as {status_text}!')
    
    return redirect('admin_orders')


def handler404(request, exception):
    """
    Custom 404 error handler
    """
    return render(request, 'store/404.html', status=404)

def handler500(request):
    """
    Custom 500 error handler
    """
    return render(request, 'store/500.html', status=500)

# Debug Views (remove in production)
def debug_session(request):
    """
    Debug view to check session and user status
    """
    if not request.user.is_staff:
        return HttpResponseForbidden("Access denied")
    
    session_info = {
        'user': str(request.user),
        'is_authenticated': request.user.is_authenticated,
        'is_staff': request.user.is_staff,
        'is_superuser': request.user.is_superuser,
        'session_keys': list(request.session.keys()),
        'session_data': {key: request.session.get(key) for key in request.session.keys()},
    }
    
    return render(request, 'store/debug_session.html', {'session_info': session_info})

def debug_database(request):
    """
    Debug view to check database content
    """
    if not request.user.is_staff:
        return HttpResponseForbidden("Access denied")
    
    db_info = {
        'total_users': User.objects.count(),
        'total_products': Product.objects.count(),
        'total_orders': Order.objects.count(),
        'total_categories': Category.objects.count(),
        'recent_orders': Order.objects.select_related('user').order_by('-created_at')[:5],
        'low_stock_products': Product.objects.filter(stock_quantity__lte=5),
    }
    
    return render(request, 'store/debug_database.html', {'db_info': db_info})
@login_required
def checkout(request):
    """
    Handle order checkout and payment process
    """
    cart_items = Cart.objects.filter(user=request.user).select_related('product')
    
    
    if not cart_items:
        messages.error(request, 'Your cart is empty!')
        return redirect('cart')
    
    # Check stock availability
    for item in cart_items:
        if item.quantity > item.product.stock_quantity:
            messages.error(request, f'Sorry, only {item.product.stock_quantity} {item.product.name} available in stock.')
            return redirect('cart')
    
    # Calculate totals using Decimal
    subtotal = Decimal('0.00')
    for item in cart_items:
        item_total = item.product.price * Decimal(item.quantity)
        subtotal += item_total
    
    # Calculate tax (10%) using Decimal
    tax_rate = Decimal('0.18')
    tax = subtotal * tax_rate
    total_amount = subtotal + tax
    
    if request.method == 'POST':
        shipping_address = request.POST.get('shipping_address', '').strip()
        payment_method = request.POST.get('paymentMethod', 'credit_card')
        
        if not shipping_address:
            messages.error(request, 'Please provide a shipping address.')
            return render(request, 'store/checkout.html', {
                'cart_items': cart_items,
                'subtotal': subtotal,
                'tax': tax,
                'total_amount': total_amount
            })
        
        # Create order
        order = Order.objects.create(
            user=request.user,
            total_amount=total_amount,
            shipping_address=shipping_address,
            payment_status=(payment_method != 'cod')  
        )
        
        # Create order items and update product stock
        for cart_item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                quantity=cart_item.quantity,
                price=cart_item.product.price
            )
            
            # Update product stock
            cart_item.product.stock_quantity -= cart_item.quantity
            cart_item.product.save()
        
        # Clear cart
        cart_items.delete()
        
        # Add payment method to message
        payment_methods = {
            'credit_card': 'Credit/Debit Card',
            'paypal': 'PayPal',
            'cod': 'Cash on Delivery'
        }
        
        messages.success(request, f'Order #{order.id} placed successfully! Payment method: {payment_methods.get(payment_method, "Credit Card")}')
        return redirect('order_success', order_id=order.id)
    
    return render(request, 'store/checkout.html', {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'tax': tax,
        'total_amount': total_amount
    })


from decimal import Decimal

@login_required
def cart(request):
    """
    Simple cart view without Decimal complications
    """
    cart_items = Cart.objects.filter(user=request.user).select_related('product')
    
    
    subtotal = 0.0
    for item in cart_items:
        
        price_float = float(item.product.price)
        item_total = price_float * item.quantity
        subtotal += item_total
    
    
    tax = subtotal * 0.10
    total = subtotal + tax
    
    return render(request, 'store/cart.html', {
        'cart_items': cart_items,
        'subtotal': round(subtotal, 2),
        'tax': round(tax, 2),
        'total': round(total, 2)
    })

@login_required
def add_to_cart(request, product_id):
    
    product = get_object_or_404(Product, id=product_id)
    
   
    if product.stock_quantity <= 0:
        messages.error(request, 'Sorry, this product is out of stock.')
        return redirect('product_list')
    
   
    cart_item, created = Cart.objects.get_or_create(
        user=request.user,
        product=product,
        defaults={'quantity': 1}
    )
    
    if not created:
        if cart_item.quantity + 1 > product.stock_quantity:
            messages.error(request, f'Only {product.stock_quantity} items available.')
        else:
            cart_item.quantity += 1
            cart_item.save()
            messages.success(request, f'{product.name} added to cart!')
    else:
        messages.success(request, f'{product.name} added to cart!')
    
    return redirect('product_list')

@login_required
def remove_from_cart(request, cart_item_id):
   
    cart_item = get_object_or_404(Cart, id=cart_item_id, user=request.user)
    cart_item.delete()
    messages.success(request, 'Item removed from cart!')
    return redirect('cart')

@login_required
def update_cart_quantity(request, cart_item_id):
  
    if request.method == 'POST':
        cart_item = get_object_or_404(Cart, id=cart_item_id, user=request.user)
        new_quantity = int(request.POST.get('quantity', 1))
        
        if new_quantity <= 0:
            cart_item.delete()
            messages.success(request, 'Item removed from cart!')
        else:
            cart_item.quantity = new_quantity
            cart_item.save()
            messages.success(request, 'Cart updated!')
    
    return redirect('cart')
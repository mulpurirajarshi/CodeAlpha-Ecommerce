
from django.shortcuts import render, redirect, get_object_or_404
from .models import Product, Order, OrderItem

from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.shortcuts import redirect



# Display all products on homepage
def home(request):
    query = request.GET.get('q')

    if query:
        products = Product.objects.filter(
            name__icontains=query
        )
    else:
        products = Product.objects.all()

    return render(request, 'store/home.html', {
        'products': products,
        'query': query
    })

# Add product to shopping cart
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    cart = request.session.get('cart', {})
    product_id = str(product.id)

    current_quantity = cart.get(product_id, 0)

    if product.stock <= 0:
        messages.error(request, 'Sorry! This product is out of stock.')

    elif current_quantity >= product.stock:
        messages.error(
            request,
            'Sorry! Only available stock can be added to your cart.'
        )

    else:
        cart[product_id] = current_quantity + 1
        request.session['cart'] = cart
        messages.success(request, 'Product added to cart successfully!')

    return redirect('cart')



# Display shopping cart
def cart(request):
    cart_items = []
    total = 0

    cart = request.session.get('cart', {})

    for product_id, quantity in cart.items():
        product = get_object_or_404(Product, id=product_id)

        subtotal = product.price * quantity
        total += subtotal

        cart_items.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal
        })

    return render(request, 'store/cart.html', {
        'cart_items': cart_items,
        'total': total
    })


# Remove product from cart
def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})

    product_id = str(product_id)

    if product_id in cart:
        del cart[product_id]

    request.session['cart'] = cart

    return redirect('cart')

# User Registration
def register(request):

    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')

    else:
        form = UserCreationForm()

    return render(request, 'store/register.html', {'form': form})


# User Login
def login_view(request):

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password!')

    return render(request, 'store/login.html')


# User Logout
def logout_view(request):

    if request.method == 'POST':
        logout(request)

    return redirect('home')




def checkout(request):
    # Check whether the user is logged in
    if not request.user.is_authenticated:
        return redirect('login')

    cart = request.session.get('cart', {})

    # Check whether the cart is empty
    if not cart:
        return redirect('cart')

    cart_items = []
    total = 0

    # Calculate total price
    for product_id, quantity in cart.items():
        product = get_object_or_404(Product, id=product_id)

        subtotal = product.price * quantity
        total += subtotal

        cart_items.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal
        })

    if request.method == 'POST':

        # Check stock availability before placing order
        for item in cart_items:
            if item['quantity'] > item['product'].stock:
                messages.error(
                    request,
                    f"Sorry! Only {item['product'].stock} units "
                    f"of {item['product'].name} are available."
                )
                return redirect('cart')

        customer_name = request.POST.get('customer_name', '').strip()
        address = request.POST.get('address', '').strip()
        phone = request.POST.get('phone', '').strip()
        payment_method = request.POST.get('payment_method')

# Validate customer details
        if len(customer_name) < 3:
            messages.error(request, 'Name must contain at least 3 characters.')
            return redirect('checkout')

        if len(address) < 10:
            messages.error(request, 'Please enter a complete address.')
            return redirect('checkout')

    

        if not phone.isdigit() or len(phone) != 10:
            messages.error(request, 'Please enter a valid 10-digit phone number.')
            return redirect('checkout')

        # Create order
        order = Order.objects.create(
            user=request.user,
            customer_name=customer_name,
            address=address,
            phone=phone,
            payment_method=payment_method,
            payment_status='Pending',
            total_price=total
        )

        # Create order items and reduce stock
        for item in cart_items:
            product = item['product']
            quantity = item['quantity']

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=product.price
            )

            # Reduce product stock
            product.stock -= quantity
            product.save()

        # Clear cart after successful order
        request.session['cart'] = {}

        return render(request, 'store/order_success.html', {
            'order': order
        })

    return render(request, 'store/checkout.html', {
        'cart_items': cart_items,
        'total': total
    })

def order_history(request):
    if not request.user.is_authenticated:
        return redirect('login')

    orders = Order.objects.filter(
        user=request.user
    ).order_by('-order_date')

    return render(request, 'store/order_history.html', {
        'orders': orders
    })


def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    return render(request, 'store/product_detail.html', {
        'product': product
    })

# Increase product quantity in cart
def increase_quantity(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    cart = request.session.get('cart', {})
    product_id = str(product.id)

    current_quantity = cart.get(product_id, 0)

    if current_quantity < product.stock:
        cart[product_id] = current_quantity + 1
        request.session['cart'] = cart
    else:
        messages.error(
            request,
            f"Only {product.stock} units of {product.name} are available."
        )

    return redirect('cart')


# Decrease product quantity in cart
def decrease_quantity(request, product_id):
    cart = request.session.get('cart', {})
    product_id = str(product_id)

    if product_id in cart:
        cart[product_id] -= 1

        if cart[product_id] <= 0:
            del cart[product_id]

    request.session['cart'] = cart

    return redirect('cart')

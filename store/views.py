
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction
from .models import Product, Order, OrderItem
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm


def home(request):
    products = Product.objects.all()
    cart = request.session.get('cart', {})
    cart_count = sum(cart.values())

    return render(request, 'store/home.html', {
        'products': products,
        'cart_count': cart_count,
    })


def add_to_cart(request, product_id):
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)

        cart = request.session.get('cart', {})
        product_id = str(product.id)

        if product.stock <= 0:
            messages.error(request, "Product is out of stock.")
        else:
            current_quantity = cart.get(product_id, 0)

            if current_quantity < product.stock:
                cart[product_id] = current_quantity + 1
                request.session['cart'] = cart
                request.session.modified = True
                messages.success(request, "Product added to cart!")
            else:
                messages.error(request, "Not enough stock available.")

    return redirect('home')


def cart_view(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0

    for product_id, quantity in cart.items():
        product = Product.objects.filter(id=product_id).first()

        if product:
            subtotal = product.price * quantity
            total += subtotal

            cart_items.append({
                'product': product,
                'quantity': quantity,
                'subtotal': subtotal,
            })

    return render(request, 'store/cart.html', {
        'cart_items': cart_items,
        'total': total,
    })


def update_cart(request, product_id):
    if request.method == 'POST':
        cart = request.session.get('cart', {})
        product = get_object_or_404(Product, id=product_id)

        try:
            quantity = int(request.POST.get('quantity', 1))
        except (ValueError, TypeError):
            quantity = 0

        if quantity <= 0:
            cart.pop(str(product_id), None)
        elif quantity <= product.stock:
            cart[str(product_id)] = quantity
        else:
            messages.error(request, "Requested quantity is not available.")

        request.session['cart'] = cart
        request.session.modified = True

    return redirect('cart')


def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    cart.pop(str(product_id), None)

    request.session['cart'] = cart
    request.session.modified = True

    messages.success(request, "Product removed from cart.")
    return redirect('cart')


def product_details(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    return render(
        request,
        'store/product_detail.html',
        {'product': product}
    )


def checkout(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0

    for product_id, quantity in cart.items():
        product = Product.objects.filter(id=product_id).first()

        if product:
            subtotal = product.price * quantity
            total += subtotal

            cart_items.append({
                'product': product,
                'quantity': quantity,
                'subtotal': subtotal,
            })

    if not cart_items:
        messages.error(request, "Your cart is empty.")
        return redirect('cart')

    if request.method == 'POST':
        customer_name = request.POST.get('customer_name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()

        if not all([customer_name, email, phone, address]):
            messages.error(request, "Please fill in all delivery details.")
            return render(request, 'store/checkout.html', {
                'cart_items': cart_items,
                'total': total,
            })

        try:
            with transaction.atomic():
                order_total = 0
                locked_products = []

                for product_id, quantity in cart.items():
                    product = Product.objects.select_for_update().get(
                        id=product_id
                    )

                    if quantity <= 0 or product.stock < quantity:
                        raise ValueError(
                            f"Insufficient stock for {product.name}."
                        )

                    locked_products.append((product, quantity))
                    order_total += product.price * quantity

                order = Order.objects.create(
                    customer_name=customer_name,
                    email=email,
                    phone=phone,
                    address=address,
                    total_amount=order_total,
                    payment_method='Cash on Delivery'
                )

                for product, quantity in locked_products:
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        quantity=quantity,
                        price=product.price
                    )

                    product.stock -= quantity
                    product.save(update_fields=['stock'])

        except Product.DoesNotExist:
            messages.error(request, "A product in your cart is unavailable.")
            return redirect('cart')

        except ValueError as error:
            messages.error(request, str(error))
            return redirect('cart')

        request.session['cart'] = {}
        request.session['last_order_id'] = order.id
        request.session.modified = True

        return redirect('order_success', order_id=order.id)

    return render(request, 'store/checkout.html', {
        'cart_items': cart_items,
        'total': total,
    })


def order_success(request, order_id):
    if request.session.get('last_order_id') != order_id:
        messages.error(request, "Please place an order first.")
        return redirect('home')

    order = get_object_or_404(Order, id=order_id)

    return render(request, 'store/order_success.html', {
        'order': order,
    })

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful!")
            return redirect('home')
    else:
        form = UserCreationForm()

    return render(request, 'store/register.html', {
        'form': form
    })


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, "Login successful!")
            return redirect('home')
    else:
        form = AuthenticationForm()

    return render(request, 'store/login.html', {
        'form': form
    })


def user_logout(request):
    logout(request)
    messages.success(request, "You have logged out successfully.")
    return redirect('home')


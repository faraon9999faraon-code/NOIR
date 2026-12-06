from decimal import Decimal, InvalidOperation
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.urls import reverse
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from .models import Category, Product, Order, OrderItem


# =========================================================
# 01. HOME PAGE
# =========================================================

def index(request):

    categories = Category.objects.filter(
        is_active=True
    )

    new_arrivals = Product.objects.filter(
        is_active=True,
        is_new=True
    ).select_related("category")[:4]

    best_sellers = Product.objects.filter(
        is_active=True,
        is_bestseller=True
    ).select_related("category")[:4]

    context = {
        "categories": categories,
        "new_arrivals": new_arrivals,
        "best_sellers": best_sellers,
    }

    return render(request, "main/index.html", context)


# =========================================================
# 02. PRODUCT CATALOG
# =========================================================

def catalog(request):

    products = Product.objects.filter(
        is_active=True
    ).select_related("category")

    categories = Category.objects.filter(
        is_active=True
    )

    selected_category = request.GET.get("category")
    selected_gender = request.GET.get("gender")
    search_query = request.GET.get("q")
    sort_by = request.GET.get("sort")

    if selected_category:
        products = products.filter(
            category__slug=selected_category
        )

    if selected_gender:
        products = products.filter(
            gender=selected_gender
        )

    if search_query:
        products = products.filter(
            name__icontains=search_query
        )

    if sort_by == "price_low":
        products = products.order_by("price")

    elif sort_by == "price_high":
        products = products.order_by("-price")

    elif sort_by == "newest":
        products = products.order_by("-created_at")

    context = {
        "products": products,
        "categories": categories,
        "selected_category": selected_category,
        "selected_gender": selected_gender,
        "search_query": search_query,
        "sort_by": sort_by,
    }

    return render(request, "main/catalog.html", context)


# =========================================================
# 03. PRODUCT DETAILS
# =========================================================

def product_detail(request, slug):

    product = get_object_or_404(
        Product,
        slug=slug,
        is_active=True
    )

    context = {
        "product": product,
    }

    return render(request, "main/product_detail.html", context)


# =========================================================
# 04. CART HELPER
# =========================================================

def get_cart(request):

    cart = request.session.get("cart", {})

    if not isinstance(cart, dict):
        cart = {}
        request.session["cart"] = cart

    return cart


# =========================================================
# 05. ADD PRODUCT TO CART
# =========================================================

@require_POST
def add_to_cart(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True
    )

    if product.stock <= 0:
        messages.error(request, "This product is currently out of stock.")
        return redirect("product_detail", slug=product.slug)

    try:
        quantity = int(request.POST.get("quantity", 1))
    except (ValueError, TypeError):
        quantity = 1

    if quantity < 1:
        quantity = 1

    cart = get_cart(request)

    product_key = str(product.id)
    current_quantity = cart.get(product_key, 0)

    try:
        current_quantity = int(current_quantity)
    except (ValueError, TypeError):
        current_quantity = 0

    new_quantity = min(
        current_quantity + quantity,
        product.stock
    )

    cart[product_key] = new_quantity

    request.session["cart"] = cart
    request.session.modified = True

    messages.success(
        request,
        f"{product.name} added to your cart."
    )

    return redirect("cart")


# =========================================================
# 06. SHOPPING CART
# =========================================================

def cart(request):

    session_cart = get_cart(request)

    product_ids = []

    for product_id in session_cart.keys():
        try:
            product_ids.append(int(product_id))
        except (ValueError, TypeError):
            continue

    products = Product.objects.filter(
        id__in=product_ids,
        is_active=True
    ).select_related("category")

    cart_items = []
    subtotal = Decimal("0.00")
    total_quantity = 0

    valid_cart = {}

    for product in products:

        product_key = str(product.id)

        try:
            quantity = int(session_cart.get(product_key, 0))
        except (ValueError, TypeError):
            quantity = 0

        if quantity <= 0 or product.stock <= 0:
            continue

        quantity = min(quantity, product.stock)

        item_total = product.price * quantity

        cart_items.append({
            "product": product,
            "quantity": quantity,
            "item_total": item_total,
        })

        valid_cart[product_key] = quantity

        subtotal += item_total
        total_quantity += quantity

    # Remove unavailable or invalid products
    if valid_cart != session_cart:
        request.session["cart"] = valid_cart
        request.session.modified = True

    context = {
        "cart_items": cart_items,
        "subtotal": subtotal,
        "total_quantity": total_quantity,
    }

    return render(request, "main/cart.html", context)


# =========================================================
# 07. UPDATE CART QUANTITY
# =========================================================

@require_POST
def update_cart(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id
    )

    cart = get_cart(request)
    product_key = str(product.id)

    if product_key not in cart:
        messages.error(request, "This product is not in your cart.")
        return redirect("cart")

    try:
        quantity = int(request.POST.get("quantity", 1))
    except (ValueError, TypeError):
        quantity = 1

    if quantity <= 0:
        cart.pop(product_key, None)
        messages.success(request, "Product removed from your cart.")

    elif product.stock <= 0 or not product.is_active:
        cart.pop(product_key, None)
        messages.error(request, "This product is no longer available.")

    else:
        cart[product_key] = min(quantity, product.stock)
        messages.success(request, "Cart updated.")

    request.session["cart"] = cart
    request.session.modified = True

    return redirect("cart")


# =========================================================
# 08. REMOVE PRODUCT FROM CART
# =========================================================

@require_POST
def remove_from_cart(request, product_id):

    cart = get_cart(request)

    product_key = str(product_id)

    if product_key in cart:
        cart.pop(product_key)

        request.session["cart"] = cart
        request.session.modified = True

        messages.success(request, "Product removed from your cart.")

    return redirect("cart")


# =========================================================
# 09. CHECKOUT
# =========================================================


# =========================================================
# 09. CHECKOUT
# =========================================================

def checkout(request):

    # Get cart from session
    session_cart = get_cart(request)

    if not session_cart:
        messages.warning(request, "Your shopping bag is empty.")
        return redirect("cart")

    # Prepare product IDs
    try:
        product_ids = [int(product_id) for product_id in session_cart.keys()]
    except (ValueError, TypeError):
        messages.error(request, "Your cart contains invalid products.")
        return redirect("cart")

    # Load active products
    products = Product.objects.filter(
        id__in=product_ids,
        is_active=True
    ).select_related("category")

    products_by_id = {
        product.id: product
        for product in products
    }

    # Prepare cart items and calculate subtotal
    cart_items = []
    subtotal = Decimal("0.00")
    total_quantity = 0

    for product_id in product_ids:

        product = products_by_id.get(product_id)

        if not product:
            messages.error(
                request,
                "One or more products are no longer available."
            )
            return redirect("cart")

        try:
            quantity = int(session_cart[str(product_id)])
        except (ValueError, TypeError, KeyError):
            messages.error(request, "Invalid product quantity.")
            return redirect("cart")

        if quantity <= 0 or quantity > product.stock:
            messages.error(
                request,
                f"Please update the quantity of {product.name}."
            )
            return redirect("cart")

        item_total = product.price * quantity

        cart_items.append({
            "product": product,
            "quantity": quantity,
            "item_total": item_total,
        })

        subtotal += item_total
        total_quantity += quantity

    # Fixed shipping cost
    shipping_cost = Decimal("5.00")
    total = subtotal + shipping_cost

    context = {
        "cart_items": cart_items,
        "subtotal": subtotal,
        "shipping_cost": shipping_cost,
        "total": total,
        "total_quantity": total_quantity,
        "form_data": {},
        "errors": {},
    }

    # Display checkout page
    if request.method == "GET":
        return render(request, "main/checkout.html", context)

    # Collect customer information
    customer_name = request.POST.get("customer_name", "").strip()
    email = request.POST.get("email", "").strip()
    phone = request.POST.get("phone", "").strip()
    address = request.POST.get("address", "").strip()
    city = request.POST.get("city", "").strip()
    postal_code = request.POST.get("postal_code", "").strip()

    form_data = {
        "customer_name": customer_name,
        "email": email,
        "phone": phone,
        "address": address,
        "city": city,
        "postal_code": postal_code,
    }

    errors = {}

    # Validate required fields
    required_fields = {
        "customer_name": customer_name,
        "email": email,
        "phone": phone,
        "address": address,
        "city": city,
    }

    for field, value in required_fields.items():
        if not value:
            errors[field] = "This field is required."

    # Validate email
    if email:
        try:
            validate_email(email)
        except ValidationError:
            errors["email"] = "Enter a valid email address."

    # Return form with errors
    if errors:
        context["form_data"] = form_data
        context["errors"] = errors

        return render(request, "main/checkout.html", context)

    # Create order safely
    try:

        with transaction.atomic():

            # Lock products while processing the order
            locked_products = Product.objects.select_for_update().filter(
                id__in=product_ids,
                is_active=True
            )

            locked_products_by_id = {
                product.id: product
                for product in locked_products
            }

            # Check availability again
            for item in cart_items:

                product_id = item["product"].id
                product = locked_products_by_id.get(product_id)

                if not product or product.stock < item["quantity"]:
                    raise ValueError(
                        f"Insufficient stock for {item['product'].name}."
                    )

            # Create order
            order = Order.objects.create(
                customer_name=customer_name,
                email=email,
                phone=phone,
                address=address,
                city=city,
                postal_code=postal_code,
                shipping_cost=shipping_cost,
            )

            # Create order items and update stock
            for item in cart_items:

                product = locked_products_by_id[item["product"].id]
                quantity = item["quantity"]

                OrderItem.objects.create(
                    order=order,
                    product=product,
                    product_name=product.name,
                    price=product.price,
                    quantity=quantity,
                )

                product.stock -= quantity
                product.save(update_fields=["stock", "updated_at"])

        # Clear cart only after successful transaction
        request.session["cart"] = {}
        request.session["last_order_id"] = order.id
        request.session.modified = True

        return redirect("order_success")

    except ValueError as error:

        messages.error(request, str(error))
        return redirect("cart")


# =========================================================
# 10. ORDER SUCCESS
# =========================================================

def order_success(request):

    order_id = request.session.get("last_order_id")

    if not order_id:
        return redirect("home")

    order = get_object_or_404(
        Order,
        id=order_id
    )

    return render(
        request,
        "main/order_success.html",
        {"order": order}
    )


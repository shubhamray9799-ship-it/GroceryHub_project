from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from adminpanel.models import Product
from .models import CartItem, Order, OrderItem
from django.contrib import messages
from decimal import Decimal
from adminpanel.models import Notification



@login_required
def cart_page(request):
    items = CartItem.objects.filter(user=request.user)

    for item in items:
        item.subtotal = item.product.price * item.quantity

    grand_total = sum(item.subtotal for item in items)

    return render(request, "cart/cart_page.html", {
        "items": items,
        "grand_total": grand_total
    })


@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)

    item, created = CartItem.objects.get_or_create(
        user=request.user,
        product=product
    )

    if not created:
        item.quantity += 1

    item.save()
    return redirect("cart_page")


@login_required
def update_quantity(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, user=request.user)
    action = request.POST.get("action")

    if action == "increase":
        item.quantity += 1
    elif action == "decrease" and item.quantity > 1:
        item.quantity -= 1

    item.save()
    return redirect("cart_page")


@login_required
def remove_item(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, user=request.user)
    item.delete()
    return redirect("cart_page")

@login_required
def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, "cart/order_success.html", {"order": order})

# -------------------------------
# NEW CHECKOUT (FULL FORM)
# -------------------------------
@login_required
def checkout_page(request):
    cart_items = CartItem.objects.filter(user=request.user)

    if not cart_items:
        messages.error(request, "Your cart is empty.")
        return redirect("cart_page")

    total = sum(item.product.price * item.quantity for item in cart_items)

    if request.method == "POST":
        # 1️⃣ Create ORDER (ONCE)
        order = Order.objects.create(
            user=request.user,
            full_name=request.POST.get("full_name"),
            phone=request.POST.get("phone"),
            address=request.POST.get("address"),
            city=request.POST.get("city"),
            postal_code=request.POST.get("postal_code"),
            country=request.POST.get("country"),
            total_amount=total,
        )

        # 2️⃣ Create ORDER ITEMS (MULTIPLE)
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price
            )

        # 3️⃣ CREATE NOTIFICATION (ONCE ONLY)
        Notification.objects.create(
            message=f"🛒 New Order #{order.id} placed by {request.user.username}"
        )

        # 4️⃣ CLEAR CART
        cart_items.delete()

        # 5️⃣ REDIRECT (VERY IMPORTANT)
        return redirect("order_success", order_id=order.id)

    return render(request, "cart/checkout.html", {
        "cart_items": cart_items,
        "total": total,
    })


# ---------- ORDER HISTORY / DETAILS --------------

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "cart/order_history.html", {"orders": orders})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, "cart/order_detail.html", {"order": order})





from django.http import JsonResponse

@login_required
def add_to_cart_ajax(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)


    item, created = CartItem.objects.get_or_create(
        user=request.user,
        product=product,
        defaults={'quantity': 1}
    )

    if not created:
        item.quantity += 1
        item.save()

    return JsonResponse({
        "quantity": item.quantity
    })


@login_required
def update_cart_ajax(request, product_id):
    action = request.GET.get("action")
    item = get_object_or_404(CartItem, user=request.user, product_id=product_id)

    if action == "plus":
        item.quantity += 1
    elif action == "minus":
        item.quantity -= 1

    if item.quantity <= 0:
        item.delete()
        return JsonResponse({"quantity": 0})

    item.save()
    return JsonResponse({"quantity": item.quantity})

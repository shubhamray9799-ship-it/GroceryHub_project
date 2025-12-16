from django.shortcuts import render
from adminpanel.models import Product  # Product model from adminpanel

from cart.models import CartItem


def product_list(request):
    products = Product.objects.filter(is_active=True)

    cart_quantities = {}

    if request.user.is_authenticated:
        items = CartItem.objects.filter(user=request.user)
        cart_quantities = {item.product_id: item.quantity for item in items}

    return render(request, "products/product_list.html", {
        "products": products,
        "cart_quantities": cart_quantities,
    })

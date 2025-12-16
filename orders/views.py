from django.shortcuts import render
from adminpanel.models import Shop
from .models import Order, OrderItem

def shop_orders(request):
    shop = Shop.objects.get(owner=request.user)
    orders = Order.objects.filter(shop=shop).order_by("-created_at")
    return render(request, "shop_orders.html", {"orders": orders})



def shop_order_detail(request, order_id):
    order = Order.objects.get(id=order_id)
    items = OrderItem.objects.filter(order=order)
    return render(request, "shop_order_detail.html", {
        "order": order,
        "items": items,
    })

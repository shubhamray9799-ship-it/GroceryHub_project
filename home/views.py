from django.shortcuts import render, get_object_or_404
from adminpanel.models import Product, Shop
from django.contrib.auth.decorators import login_required
from cart.models import Order
from django.db.models import Sum
from cart.models import OrderItem


# 🔍 SEARCH PRODUCTS (search only in adminpanel products now)
def search_products(request):
    query = request.GET.get('q', '')

    products = Product.objects.filter(name__icontains=query)

    return render(request, 'home/search_results.html', {
        'products': products,
        'query': query
    })


# 🏪 SHOW ALL SHOPS
def shop_list(request):
    shops = Shop.objects.all()
    return render(request, "home/shop_list.html", {"shops": shops})


# 🛒 SHOW PRODUCTS OF ONE SHOP
def shop_products(request, shop_id):
    shop = get_object_or_404(Shop, id=shop_id)
    products = Product.objects.filter(shop=shop)

    return render(request, "home/shop_products.html", {
        "shop": shop,
        "products": products,
    })



from django.db.models import Sum
from cart.models import OrderItem
from adminpanel.models import Product


def home_page(request):
    # 🔥 Top 8 most purchased ACTIVE products only
    popular_products = (
        Product.objects
        .filter(is_active=True)                 # ✅ IMPORTANT FIX
        .annotate(total_sold=Sum("orderitem__quantity"))
        .order_by("-total_sold")[:8]
    )

    # 🛒 Cart quantities (same as product_list)
    cart_quantities = {}
    if request.user.is_authenticated:
        from cart.models import CartItem
        items = CartItem.objects.filter(
            user=request.user,
            product__is_active=True             # ✅ safety filter
        )
        cart_quantities = {item.product_id: item.quantity for item in items}

    return render(request, "home/home.html", {
        "popular_products": popular_products,
        "cart_quantities": cart_quantities,
    })




def profile(request):
    return render(request)





@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'home/my_orders.html', {'orders': orders})




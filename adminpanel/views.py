from django.shortcuts import render, redirect, get_object_or_404
from cart.models import Order
from django.contrib import messages
from adminpanel.models import Notification,Product
from .utils import is_valid_price
from django.contrib.auth.models import User
from django.db.models import Sum
from adminpanel.models import Product, Category
from accounts.models import AdminProfile
from django.contrib.auth.hashers import check_password
from django.utils.timezone import now
from datetime import timedelta




def admin_register(request):
    # ❗ If any admin exists, block new registrations
    if AdminProfile.objects.exists():
        return render(request, "adminpanel/register.html", {
            "error": "Admin is already registered"
        })

    if request.method == "POST":
        name = request.POST.get("name")
        phone = request.POST.get("phone")
        shopname = request.POST.get("shopname")
        shop_address = request.POST.get("shop_address")
        email = request.POST.get("email")
        password = request.POST.get("password")

        AdminProfile.objects.create(
            name=name,
            phone=phone,
            shopname=shopname,
            shop_address=shop_address,
            email=email,
            password=password  # auto-hash happens in model
        )

        return redirect("admin_login")

    return render(request, "adminpanel/register.html")


def admin_login(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        try:
            admin = AdminProfile.objects.get(email=email)
            if check_password(password, admin.password):
                # ✅ store admin id in session
                request.session["admin_id"] = admin.id
                return redirect("admin_dashboard")
            else:
                messages.error(request, "Invalid password")
        except AdminProfile.DoesNotExist:
            messages.error(request, "Admin not found")

    return render(request, "adminpanel/login.html")


# ----------------------------
# ADMIN DASHBOARD
# ----------------------------
def admin_dashboard(request):
    products = Product.objects.filter(is_active=True)

    notifications = Notification.objects.filter(is_read=False).order_by("-created_at")
    admin_id = request.session.get("admin_id")
    admin_user = AdminProfile.objects.get(id=admin_id)

    # 📊 DASHBOARD COUNTS
    total_products = Product.objects.count()
    new_orders = Order.objects.filter(status="pending").count()
    total_users = User.objects.filter(is_staff=False).count()
    today_sales = (
        Order.objects.filter(status="delivered")
        .aggregate(total=Sum("total_amount"))["total"] or 0
    )

    # ✅ RECENT ORDERS (latest 5)
    recent_orders = Order.objects.select_related("user").order_by("-created_at")[:5]

    if request.method == "POST":
        name = request.POST.get("name")
        price_str = request.POST.get("price")
        category_name = request.POST.get("category")  # ✅ FIX
        description = request.POST.get("description")
        image = request.FILES.get("image")

        # ✅ PRICE VALIDATION
        valid, result = is_valid_price(price_str)
        if not valid:
            messages.error(request, result)
            return redirect("admin_dashboard")

        # ✅ GET OR CREATE CATEGORY
        category_obj, created = Category.objects.get_or_create(
            name=category_name
        )

        # ✅ CREATE PRODUCT
        Product.objects.create(
            name=name,
            price=result,
            category=category_obj,  # ✅ FIX
            description=description,
            image=image
        )

        messages.success(request, "Product added successfully")
        return redirect("admin_dashboard")

    return render(request, "adminpanel/dashboard.html", {
        "products": products,
        "notifications": notifications,
        "notification_count": notifications.count(),
        "recent_orders": recent_orders,

        # 📊 DASHBOARD STATS
        "total_products": total_products,
        "new_orders": new_orders,
        "total_users": total_users,
        "today_sales": today_sales,
        "admin": admin_user,  # ✅ ADD THIS
    })





# ----------------------------
# MANAGE PRODUCTS PAGE
# ----------------------------
def manage_products(request):
    products = Product.objects.filter(is_active=True)

    return render(request, "adminpanel/manage_products.html", {"products": products})


# ----------------------------
# EDIT PRODUCT
# ----------------------------
def edit_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method == "POST":
        product.name = request.POST.get("name")
        product.price = request.POST.get("price")
        product.description = request.POST.get("description")

        category_name = request.POST.get("category").strip()

        category_obj, _ = Category.objects.get_or_create(
            name__iexact=category_name,
            defaults={"name": category_name}
        )

        product.category = category_obj  # ✅ FIXED

        if request.FILES.get("image"):
            product.image = request.FILES.get("image")

        product.save()
        messages.success(request, "Product updated successfully")
        return redirect("manage_products")

    return render(request, "adminpanel/edit_product.html", {"product": product})



# ----------------------------
# DELETE PRODUCT
# ----------------------------
def delete_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    product.is_active = False
    product.save()
    messages.success(request, "Product disabled successfully")
    return redirect("manage_products")






def admin_orders(request):
    orders = Order.objects.all().order_by('-id')  # newest first
    return render(request, 'adminpanel/orders.html', {'orders': orders})



def approve_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    order.status = "processing"
    order.save()

    messages.success(request, f"Order #{order.id} approved successfully.")
    return redirect("admin_orders")




def track_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, "adminpanel/track_order.html", {"order": order})

def reject_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    order.status = "rejected"
    order.save()

    messages.error(request, f"Order #{order.id} has been rejected.")
    return redirect("admin_orders")



from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from cart.models import Order

def update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    if request.method == "POST":
        new_status = request.POST.get("status")
        order.status = new_status
        order.save()

        messages.success(
            request,
            f"Order #{order.id} updated to {new_status.title()}."
        )

        # 👇 stay on order detail page
        return redirect(request.META.get("HTTP_REFERER", "admin_orders"))




def mark_notification_read(request, notification_id):
    notification = get_object_or_404(Notification, id=notification_id)
    notification.is_read = True
    notification.save()
    return redirect("admin_dashboard")


def admin_order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    if request.method == "POST":
        new_status = request.POST.get("status")
        order.status = new_status
        order.save()
        messages.success(request, "Order status updated successfully")
        return redirect("admin_order_detail", order_id=order.id)

    return render(request, "adminpanel/admin_order_detail.html", {
        "order": order
    })


def admin_sales_report(request):
    orders = Order.objects.filter(status="delivered")
    return render(request, "adminpanel/sales_report.html", {"orders": orders})


def admin_settings(request):
    return render(request, "adminpanel/settings.html")


def admin_categories(request):
    categories = Category.objects.all()

    if request.method == "POST":
        name = request.POST.get("name").strip()

        if not name:
            messages.error(request, "Category name cannot be empty")
            return redirect("admin_categories")

        category, created = Category.objects.get_or_create(
            name__iexact=name,
            defaults={"name": name}
        )

        if created:
            messages.success(request, "Category added successfully")
        else:
            messages.warning(request, "Category already exists")

        return redirect("admin_categories")

    return render(request, "adminpanel/categories.html", {
        "categories": categories
    })



def delete_category(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    category.delete()
    messages.error(request, "Category deleted")
    return redirect("admin_categories")


def admin_sales_report(request):
    today = now().date()

    last_7_days = Order.objects.filter(
        status="delivered",
        created_at__date__gte=today - timedelta(days=6)
    )

    weekly_data = (
        last_7_days
        .extra(select={'day': "date(created_at)"})
        .values('day')
        .annotate(total=Sum('total_amount'))
        .order_by('day')
    )

    monthly_data = (
        Order.objects.filter(status="delivered")
        .extra(select={'month': "strftime('%%m', created_at)"})
        .values('month')
        .annotate(total=Sum('total_amount'))
        .order_by('month')
    )

    return render(request, "adminpanel/sales_report.html", {
        "weekly_data": weekly_data,
        "monthly_data": monthly_data,
    })

def admin_logout(request):
    request.session.flush()
    return redirect("admin_login")

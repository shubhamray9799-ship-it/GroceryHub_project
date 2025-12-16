from django.urls import path
from . import views
from .views import approve_order, track_order

urlpatterns = [
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),

    path("manage-products/", views.manage_products, name="manage_products"),

    path("edit-product/<int:product_id>/", views.edit_product, name="edit_product"),

    path("delete-product/<int:product_id>/", views.delete_product, name="delete_product"),

    path("admin_orders/", views.admin_orders, name="admin_orders"),

    path("order/<int:order_id>/approve/", approve_order, name="approve_order"),

    path("order/<int:order_id>/track/", track_order, name="track_order"),

    path("order/<int:order_id>/reject/", views.reject_order, name="reject_order"),

    path("order/<int:order_id>/update-status/", views.update_order_status, name="update_order_status"),

    path("", views.admin_login, name="admin_login"),

    path("register/", views.admin_register, name="admin_register"),

    path("notification/read/<int:notification_id>/", views.mark_notification_read, name="mark_notification_read"),

    path("orders/<int:order_id>/", views.admin_order_detail, name="admin_order_detail"),

    path("sales/", views.admin_sales_report, name="admin_sales_report"),

    path("categories/", views.admin_categories, name="admin_categories"),
    
    path("settings/", views.admin_settings, name="admin_settings"),

    path('categories/delete/<int:category_id>/', views.delete_category, name='delete_category'),

    path("logout/", views.admin_logout, name="admin_logout"),


]




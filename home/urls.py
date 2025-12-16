from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_page, name='home_page'),

    path('search/', views.search_products, name='search'),

    path('profile/',views.profile,name='profile'),

    path('my-orders/', views.my_orders, name='my_orders'),

]


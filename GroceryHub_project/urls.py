"""
URL configuration for GroceryHub_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""


from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from home.views import shop_list, shop_products

urlpatterns=[
    path('',include('accounts.urls')),
    path("adminpanel/", include("adminpanel.urls")),
    path('home/', include('home.urls')),
    path('products/',include('products.urls')),
    path("cart/", include("cart.urls")),


    path("shops/", shop_list, name="shop_list"),
    path("shop/<int:shop_id>/products/", shop_products, name="shop_products"),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)





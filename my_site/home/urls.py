from django.contrib import admin
from django.urls import path
from home import views
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth.decorators import login_required
from .views import add_to_cart
from .views import cart_count
from .views import shipping_page_view
from .views import update_delivery_option
from .views import move_to_order_placed
from .views import orders 


urlpatterns = [
    path('move_to_order_placed/', move_to_order_placed, name='move_to_order_placed'),
    path('update_delivery_option/<int:cart_item_id>/', views.update_delivery_option, name='update_delivery_option'),
    path('cart_count/', views.cart_count, name='cart_count'),
    path('add_to_cart/<str:product_id>/', views.add_to_cart, name='add_to_cart'),
    path("", views.index, name='login'),
    path("homepage/",views.homepage, name='homepage'),
    path("logout/", views.logoutUser, name='logout'),
    path("signup/", views.signupUser, name='signup'),
    path('shipping/', views.shipping_page_view, name='shipping'),
    path("checkout/", views.checkout, name='checkout'),
    path("orders/", views.orders, name='orders'),
    path("contact", views.contact, name='contact'),  
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

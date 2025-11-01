from django.contrib import admin
from home.models import Contact
from home.models import Customer
from home.models import Product
from home.models import Cart
from home.models import DeliveryOption
from home.models import OrderPlaced

# Register your models here.
admin.site.register(Contact)

admin.site.register(Customer)

admin.site.register(Product)

admin.site.register(Cart)

admin.site.register(DeliveryOption)

admin.site.register(OrderPlaced)
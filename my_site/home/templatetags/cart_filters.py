# my_app/templatetags/cart_filters.py

from django import template

register = template.Library()

@register.filter(name='cart_quantity_total')
def cart_quantity_total(cart_items):
    return sum(item.quantity for item in cart_items)

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, HttpResponse, redirect, get_object_or_404
from datetime import datetime, timedelta
from django.contrib import messages
from django.contrib.auth.models import User, auth
from django.contrib.auth import logout, authenticate, login
from home.models import Contact
from .models import Cart
from .models import Product, DeliveryOption
from decimal import Decimal
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.http import HttpResponseBadRequest
from django.http import JsonResponse, HttpResponseRedirect
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Sum
from .models import Customer 
from .models import OrderPlaced 
from django.core.exceptions import ObjectDoesNotExist
from .models import STATE_CHOICES  

# define your views here
def update_delivery_option(request, cart_item_id):
    if request.method == 'POST':
        selected_delivery_option_id = request.POST.get('delivery_option')

        try:
            # Retrieve the cart item from the database
            cart_item = Cart.objects.get(id=cart_item_id)

            # Update the delivery option for the cart item
            cart_item.delivery_option_id = selected_delivery_option_id
            cart_item.save()

            # Redirect back to the checkout page
            return HttpResponseRedirect(reverse('checkout'))
        
        except Cart.DoesNotExist:
            # Return an error message if the cart item does not exist
            return JsonResponse({'error': 'Cart item does not exist'}, status=404)
        
        except Exception as e:
            # Return a generic error message
            return JsonResponse({'error': str(e)}, status=500)

    else:
        # Return an error response if the request method is not POST
        return JsonResponse({'error': 'Only POST requests are allowed for this endpoint'}, status=405)


def cart_count(request):
    if request.user.is_authenticated:
        # Get the total quantity of items in the user's cart
        total_quantity = Cart.objects.filter(user=request.user).aggregate(total_quantity=Sum('quantity'))['total_quantity']
        cart_count = total_quantity if total_quantity is not None else 0
    else:
        cart_count = 0
    
    return JsonResponse({'cart_count': cart_count})


def add_to_cart(request, product_id):
    # Retrieve the product object using the product_id
    product = get_object_or_404(Product, id=product_id)

    # Check if the user already has a cart, otherwise create a new one
    cart, created = Cart.objects.get_or_create(user=request.user, product=product)

    if not created:
        # If the cart already exists, increment the quantity
        cart.quantity += 1
        cart.save()

    
    # Redirect the user back to the homepage
    return redirect('homepage')


def get_rating_image(rating_stars):
    # Define your mapping logic here
    rating_images = {
        0: 'rating-0.png',
        0.5: 'rating-0.5.png',
        1: 'rating-1.0.png',
        1.5: 'rating-1.5.png',
        2: 'rating-2.0.png',
        2.5: 'rating-2.5.png',
        3: 'rating-3.0.png',
        4: 'rating-4.0.png',
        4.5: 'rating-4.5.png',
        5: 'rating-5.0.png',
    }

    # Return the corresponding image filename from the mapping
    return rating_images.get(rating_stars, 'rating-0.png') # Default to 'rating-0.png' if rating is not found


@csrf_exempt
def index(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        # check if user has entered correct credentials or the user is not logged in
        user = authenticate(username=username, password=password)

        if user is not None:
            # A backend authenticated the credentials
            login(request, user)
            return redirect("homepage")
        else:
            # No backend authenticated the credentials
            messages.error(request, "Invalid username or password.")
            return render(request, 'login.html')

    return render(request, 'login.html')


@login_required
def homepage(request):
    # Redirect anonymous users to the login page
    if request.user.is_anonymous:
        return redirect("/")
    
    
    # Retrieve all products from the database
    products = Product.objects.all()  
    
    for product in products:
        # Assuming 'rating' is a field in your Product model
        product.rating_image = get_rating_image(product.rating_stars)
    
    return render(request, 'homepage.html', {'products': products})
 

def logoutUser(request):
  logout(request)
  return redirect("/")
  

def signupUser(request):
    if request.method == 'POST':
        # GET THE POST PARAMETERS
        username = request.POST['username']
        fname = request.POST['fname']
        lname = request.POST['lname']
        email = request.POST['email']
        pass1 = request.POST['pass1']
        pass2 = request.POST['pass2']

        # Check for erroneous inputs
        if len(username) > 10:
          messages.error(request,"Username must be under 10 character")
          return redirect('signup')

        elif not username.isalnum():
          messages.error(request,"Username should only contain letters and numbers")
          return redirect('signup')

        elif pass1 != pass2:
            messages.error(request, "Passwords do not match.")
            return redirect('signup')

        elif len(pass1) < 8:
          messages.error(request,"Password must be atleast 8 character")
          return redirect('signup')

        elif len(pass1) > 12:
          messages.error(request,"password must be under 12 character")
          return redirect('signup')

        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken')
            return redirect('signup')

        elif User.objects.filter(email=email).exists():
            messages.error(request, 'Email already taken')
            return redirect('signup')

        else:
          # Create the user
          myuser = User.objects.create_user(username, email, pass1)
          myuser.first_name = fname
          myuser.last_name = lname
          myuser.save()

          messages.success(request,"Congratulations! You've successfully created an account with Amazon! Please proceed to log in to start exploring our platform.")

          return render(request,'login.html')
          # return redirect('signup')

    else:
      return render(request,'signup.html')
  

def checkout(request):
    if request.method == 'POST':
        # Handle update quantity
        if 'update_quantity' in request.POST:
            cart_item_id = request.POST.get('cart_item_id')
            new_quantity = int(request.POST.get('quantity'))
            cart_item = Cart.objects.get(id=cart_item_id)
            cart_item.quantity = new_quantity
            cart_item.save()

        # Handle delete item
        elif 'delete_item' in request.POST:
            cart_item_id = request.POST.get('cart_item_id')
            Cart.objects.filter(id=cart_item_id).delete()

        # Redirect to avoid resubmission on page refresh
        return redirect('checkout')

    # Get cart items for the user
    cart_items = Cart.objects.filter(user=request.user)

    # Calculate total count of items
    total_items = cart_items.aggregate(total_items=Sum('quantity'))['total_items']
    total_items = total_items if total_items is not None else 0

    # Calculate total price, shipping, tax, and total
    total_price = Decimal('0')
    shipping = Decimal('0')
    tax = Decimal('0')
    total = Decimal('0')

    today = datetime.today()

    for cart_item in cart_items:
        quantity = int(cart_item.quantity)
        total_price += cart_item.product.price_rupees * Decimal(quantity)

        # Fetch the free shipping delivery option
        free_shipping_option = DeliveryOption.objects.filter(price_rupees=0).first()

        # Assign the free shipping option to cart items without a selected delivery option
        if cart_item.delivery_option is None:
            cart_item.delivery_option = free_shipping_option
            cart_item.save()

        # If a delivery option is selected for the cart item
        if cart_item.delivery_option:
            shipping += cart_item.delivery_option.price_rupees
            cart_item.delivery_date = today + timedelta(days=cart_item.delivery_option.delivery_days)
        else:
            # If no delivery option selected, set delivery date as None
            cart_item.delivery_date = None

    tax = total_price * Decimal('0.1')
    total = total_price + shipping + tax

    delivery_options = DeliveryOption.objects.all()

    # Calculate delivery dates for each delivery option
    for option in delivery_options:
        option.delivery_date = today + timedelta(days=option.delivery_days)

    context = {
        'cart_items': cart_items,
        'total_items': total_items,
        'total_price': total_price,
        'shipping': shipping,
        'tax': tax,
        'total': total,
        'delivery_options': delivery_options,
    }

    return render(request, 'checkout.html', context)


def contact(request):
     if request.method == 'POST':
         name = request.POST.get('name')
         email = request.POST.get('email')
         phone = request.POST.get('phone')
         desc = request.POST.get('desc')
         user = request.user  # Get the currently logged-in user
         contact = Contact.objects.create(user=user, name=name, email=email, phone=phone, desc=desc, date=datetime.today())
         messages.success(request, "Thank you for contacting us!")
         return redirect('contact')  # Redirect to the same page after form submission
     return render(request, 'contact.html')


def shipping_page_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        city = request.POST.get('city')
        zipcode = request.POST.get('zipcode')
        state = request.POST.get('state')

        customer = Customer(
            user=request.user,
            name=name,
            phone=phone,
            address=address,
            city=city,
            zipcode=zipcode,
            state=state
        )
        
        customer.save()

        messages.success(request, 'Thank you for sharing your shipping details. Proceed to payment to place your order.')

        return redirect('shipping')

    context = {
        'STATE_CHOICES': STATE_CHOICES,
    }
    return render(request, 'shipping.html', context)
 

def move_to_order_placed(request):
    if request.method == "POST":
        user = request.user
        cart_items = Cart.objects.filter(user=user)
        total_cost = 0  # Initialize total cost
        for cart_item in cart_items:
            # Calculate total cost based on product price and quantity
            total_cost += cart_item.product.price_rupees * cart_item.quantity
            # Create an OrderPlaced object for each cart item
            OrderPlaced.objects.create(
                user=user,
                product=cart_item.product,
                quantity=cart_item.quantity,
                total_cost=total_cost  # Assign total cost to the order
            )
            # Delete the cart item
            cart_item.delete()

        # Add a success message to the messages framework
        messages.success(request, "Thank you for placing your order with steller cart!")
        
        # Construct the JSON response
        response_data = {'message': 'Order placed successfully', 'redirect_url': reverse('shipping')}  # Dynamically generate the redirect URL
        
        # Return the JSON response
        return JsonResponse(response_data)

    # Redirect to the homepage if the request method is not POST
    return JsonResponse({'error': 'Invalid request'})


@login_required
def orders(request):
    # Retrieve orders for the current user
    orders = OrderPlaced.objects.filter(user=request.user)

    # Group orders by ordered date
    grouped_orders = {}
    for order in orders:
        ordered_date = order.ordered_date
        if ordered_date not in grouped_orders:
            grouped_orders[ordered_date] = []
        grouped_orders[ordered_date].append(order)

    return render(request, 'orders.html', {'grouped_orders': grouped_orders})
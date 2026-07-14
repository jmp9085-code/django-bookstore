from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Book, Order, OrderItem
from .cart import SessionCart
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login

# Product List
def home(request):
    books = Book.objects.all()

    # Recently Viewed Logic (Session tracking)
    recently_viewed_ids = request.session.get('recently_viewed', [])
    recently_viewed_books = Book.objects.filter(id__in=recently_viewed_ids)

    return render(request, 'home.html', {
        'books': books,
        'recently_viewed_books': recently_viewed_books
    })

# Product Detail View
def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)

    # Manage Recently Viewed Session List
    recently_viewed = request.session.get('recently_viewed', [])
    if book.id in recently_viewed:
        recently_viewed.remove(book.id)
    recently_viewed.insert(0, book.id)
    request.session['recently_viewed'] = recently_viewed[:5] # Keep last 5 items
    request.session.modified = True

    return render(request, 'book_detail.html', {'book': book})

# Cart Add
def cart_add(request, book_id):
    cart = SessionCart(request)
    book = get_object_or_404(Book, id=book_id)
    cart.add(book=book, quantity=1)
    return redirect('cart_detail')

# Cart Remove
def cart_remove(request, book_id):
    cart = SessionCart(request)
    book = get_object_or_404(Book, id=book_id)
    cart.remove(book)
    return redirect('cart_detail')


def cart_detail(request):
    cart = SessionCart(request)
    return render(request, 'cart_detail.html', {'cart': cart})


@login_required
def checkout(request):
    cart = SessionCart(request)
    if len(cart) == 0:
        return redirect('home')

    if request.method == 'POST':
        order = Order.objects.create(user=request.user, total_price=cart.get_total_price())
        for item in cart:
            OrderItem.objects.create(
                order=order,
                book=item['book'],
                price=item['price'],
                quantity=item['quantity']
            )
        cart.clear()
        return render(request, 'order_success.html', {'order': order})

    return render(request, 'checkout.html', {'cart': cart})


    # User Registration View
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})
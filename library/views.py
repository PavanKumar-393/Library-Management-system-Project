
from functools import wraps
from datetime import timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseForbidden
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Sum, Count
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.core.paginator import Paginator

from .models import Book, BorrowRecord


# Staff-only access protection
def staff_only(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        if not request.user.is_authenticated:
            return redirect('login')

        if not request.user.is_staff:
            return HttpResponseForbidden(
                "403 - You do not have permission to access this page."
            )

        return view_func(request, *args, **kwargs)

    return wrapper


# Calculate fine
def calculate_fine(record):

    if record.returned_at:
        end_date = record.returned_at
    else:
        end_date = timezone.now()

    if record.due_date and end_date > record.due_date:
        overdue_days = (end_date.date() - record.due_date.date()).days
        return overdue_days * 5

    return 0


# Home page
def home(request):
    return render(request, 'library/home.html')


# Book listing, search and category filtering
def book_list(request):

    query = request.GET.get('q', '')
    selected_category = request.GET.get('category', '')

    books = Book.objects.all().order_by('id')

    if query:
        books = books.filter(
            title__icontains=query
        ) | books.filter(
            author__icontains=query
        )

    if selected_category:
        books = books.filter(category=selected_category)

    paginator = Paginator(books, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'library/books.html', {
        'books': page_obj,
        'page_obj': page_obj,
        'query': query,
        'selected_category': selected_category,
        'categories': Book.CATEGORY_CHOICES
    })


# Edit book (staff only)
@staff_only
def edit_book(request, book_id):

    book = get_object_or_404(Book, id=book_id)

    if request.method == 'POST':

        title = request.POST.get('title')
        author = request.POST.get('author')
        stock = request.POST.get('stock')
        cover_image = request.FILES.get('cover_image')

        if not title or not author or stock is None:
            messages.error(request, "All fields are required.")

        elif not title.strip() or not author.strip():
            messages.error(request, "Title and author cannot be empty.")

        else:
            try:
                stock = int(stock)

                if stock < 0:
                    messages.error(request, "Stock cannot be negative.")

                else:
                    book.title = title.strip()
                    book.author = author.strip()
                    book.stock = stock

                    if cover_image:
                        book.cover_image = cover_image

                    book.save()

                    messages.success(request, "Book updated successfully!")
                    return redirect('book_list')

            except ValueError:
                messages.error(request, "Please enter a valid stock number.")

    return render(request, 'library/edit_book.html', {'book': book})


# User registration
def register(request):

    if request.method == 'POST':

        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if not all([name, email, password, confirm_password]):
            messages.error(request, "All fields are required.")

        elif len(email) > 150:
            messages.error(request, "Email address is too long.")

        elif User.objects.filter(email__iexact=email).exists():
            messages.error(request, "Email already registered.")

        elif password != confirm_password:
            messages.error(request, "Passwords do not match.")

        elif len(password) < 8:
            messages.error(request, "Password must contain at least 8 characters.")

        else:
            User.objects.create_user(
                username=email,
                email=email,
                first_name=name,
                password=password
            )

            messages.success(request, "Registration successful! Please log in.")
            return redirect('login')

    return render(request, 'library/register.html')


# User login
def user_login(request):

    if request.method == 'POST':

        email = request.POST.get('email')
        password = request.POST.get('password')

        if not email or not password:
            messages.error(request, "Please enter email and password.")

        else:
            try:
                user_obj = User.objects.get(email__iexact=email)

                user = authenticate(
                    request,
                    username=user_obj.username,
                    password=password
                )

                if user is not None:
                    auth_login(request, user)
                    messages.success(request, "Login successful!")
                    return redirect('home')

                else:
                    messages.error(request, "Invalid email or password.")

            except User.DoesNotExist:
                messages.error(request, "Invalid email or password.")

    return render(request, 'library/login.html')


# User logout
def user_logout(request):

    logout(request)
    messages.success(request, "You have logged out successfully.")

    return redirect('home')


# Borrow book
@login_required
@require_POST
def borrow_book(request, book_id):

    with transaction.atomic():

        book = get_object_or_404(
            Book.objects.select_for_update(),
            id=book_id
        )

        if book.stock > 0:

            BorrowRecord.objects.create(
                user=request.user,
                book=book,
                due_date=timezone.now() + timedelta(days=14)
            )

            book.stock -= 1
            book.save(update_fields=['stock'])

            messages.success(
                request,
                f"You successfully borrowed {book.title}."
            )

        else:
            messages.error(
                request,
                "Sorry! This book is out of stock."
            )

    return redirect('book_list')


# My borrowed books
@login_required
def my_borrowed_books(request):

    borrowed_books = BorrowRecord.objects.filter(
        user=request.user,
        returned_at__isnull=True
    ).select_related('book')

    for record in borrowed_books:
        record.fine = calculate_fine(record)

    return render(request, 'library/my_borrowed_books.html', {
        'borrowed_books': borrowed_books,
        'now': timezone.now()
    })


# Return book
@login_required
@require_POST
def return_book(request, record_id):

    with transaction.atomic():

        record = get_object_or_404(
            BorrowRecord.objects.select_for_update(),
            id=record_id,
            user=request.user,
            returned_at__isnull=True
        )

        book = Book.objects.select_for_update().get(
            id=record.book_id
        )

        record.returned_at = timezone.now()
        record.save(update_fields=['returned_at'])

        book.stock += 1
        book.save(update_fields=['stock'])

        messages.success(
            request,
            f"You successfully returned {book.title}."
        )

    return redirect('my_borrowed_books')


# My borrowing history
@login_required
def my_borrowing_history(request):

    borrowing_history = BorrowRecord.objects.filter(
        user=request.user
    ).select_related('book').order_by('-borrowed_at')

    for record in borrowing_history:
        record.fine = calculate_fine(record)

    return render(request, 'library/my_borrowing_history.html', {
        'borrowing_history': borrowing_history,
        'now': timezone.now()
    })


# Delete book (staff only)
@staff_only
@require_POST
def delete_book(request, book_id):

    book = get_object_or_404(Book, id=book_id)

    if BorrowRecord.objects.filter(
        book=book,
        returned_at__isnull=True
    ).exists():

        messages.error(
            request,
            "This book cannot be deleted because it is currently borrowed."
        )

    else:
        book_title = book.title
        book.delete()

        messages.success(
            request,
            f"'{book_title}' was deleted successfully."
        )

    return redirect('book_list')


# Admin dashboard (staff only)
@staff_only
def dashboard(request):

    total_books = Book.objects.count()

    available_stock = Book.objects.aggregate(
        total=Sum('stock')
    )['total'] or 0

    total_users = User.objects.count()
    registered_users = User.objects.all().order_by('-date_joined')

    currently_borrowed = BorrowRecord.objects.filter(
        returned_at__isnull=True
    ).count()

    total_returned = BorrowRecord.objects.filter(
        returned_at__isnull=False
    ).count()

    low_stock_books = Book.objects.filter(
        stock__lte=5
    ).order_by('stock')[:10]

    recent_borrowings = BorrowRecord.objects.select_related(
        'user', 'book'
    ).order_by('-borrowed_at')[:5]

    category_stats = Book.objects.values(
        'category'
    ).annotate(
        total=Count('id')
    ).order_by('category')

    context = {
        'total_books': total_books,
        'available_stock': available_stock,
        'total_users': total_users,
        'currently_borrowed': currently_borrowed,
        'total_returned': total_returned,
        'recent_borrowings': recent_borrowings,
        'low_stock_books': low_stock_books,
        'category_stats': category_stats,
        'registered_users': registered_users,
    }

    return render(request, 'library/dashboard.html', context)


# Add book (staff only)
@staff_only
def add_book(request):

    if request.method == 'POST':

        title = request.POST.get('title', '').strip()
        author = request.POST.get('author', '').strip()
        stock = request.POST.get('stock', '').strip()
        category = request.POST.get('category', 'Personal Growth')

        cover_image = request.FILES.get('cover_image')

        if not title or not author or not stock:
            messages.error(request, "Please fill in all fields.")

        else:
            try:
                stock = int(stock)

                if stock < 0:
                    messages.error(request, "Stock cannot be negative.")

                elif category not in dict(Book.CATEGORY_CHOICES):
                    messages.error(request, "Please select a valid category.")

                else:
                    Book.objects.create(
                        title=title,
                        author=author,
                        stock=stock,
                        category=category,
                        cover_image=cover_image
                    )

                    messages.success(request, "Book added successfully!")
                    return redirect('book_list')

            except ValueError:
                messages.error(request, "Please enter a valid stock number.")

    return render(request, 'library/add_book.html')

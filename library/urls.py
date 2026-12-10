from django.urls import path
from . import views 
from django.conf import settings
from django.conf.urls.static import static



urlpatterns = [
    path('', views.home, name='home'),
    path('books/', views.book_list, name= 'book_list'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('add-book/', views.add_book, name='add_book'),
    path('edit-book/<int:book_id>/', views.edit_book, name='edit_book'),
    path('delete-book/<int:book_id>/', views.delete_book, name='delete_book'),
    path('register/', views.register, name= 'register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('borrow/<int:book_id>/', views.borrow_book, name='borrow_book'),
    path('my-borrowed-books/', views.my_borrowed_books, name='my_borrowed_books'),
    path('return-book/<int:record_id>/', views.return_book, name='return_book'),
    path(
    'my-borrowing-history/',
    views.my_borrowing_history,
    name='my_borrowing_history'),
    

]


if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )



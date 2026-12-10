from django.contrib import admin

# Register your models here.

from .models import Book, BorrowRecord


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'author', 'stock')
    search_fields = ('title', 'author')


@admin.register(BorrowRecord)
class BorrowRecordAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'book', 'borrowed_at', 'returned_at')
    search_fields = ('user__username', 'book__title')
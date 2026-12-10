from django.db import models
from django.conf import settings



class Book(models.Model):
    CATEGORY_CHOICES = [
    ('Personal Growth', 'Personal Growth'),
    ('Productivity', 'Productivity'),
    ('Communication', 'Communication'),
    ('Mindset', 'Mindset'),
    ('Finance', 'Finance'),
    ('Motivation', 'Motivation'),
    ('Leadership', 'Leadership'),
    ('Psychology', 'Psychology'),
    ('Habits & Discipline', 'Habits & Discipline'),
    ('Career Development', 'Career Development'),
]

    title = models.CharField(max_length=200)
    author = models.CharField(max_length=150)
    stock = models.PositiveIntegerField(default=0)
    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES,
        default='Personal Growth'
    )
    cover_image = models.ImageField(
    upload_to='book_covers/',
    blank=True,
    null=True
    )

    def __str__(self):
        return self.title



class BorrowRecord(models.Model):
    user = models.ForeignKey(                  # who borrowed the book
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    book = models.ForeignKey(                    # which book was borrowed
        Book,
        on_delete=models.CASCADE
    )

    borrowed_at = models.DateTimeField(auto_now_add=True)   # borrow date and time

    due_date = models.DateTimeField(null=True, blank=True) 

    returned_at = models.DateTimeField(null=True, blank=True)   # return date time

    def __str__(self):
        return f"{self.user} - {self.book.title}"


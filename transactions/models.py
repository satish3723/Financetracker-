from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Category(models.Model):
    INCOME = 'income'
    EXPENSE = 'expense'
    TYPE_CHOICES = [(INCOME, 'Income'), (EXPENSE, 'Expense')]

    ICON_CHOICES = [
        ('bi-wallet2', 'Wallet'),
        ('bi-cash-coin', 'Cash'),
        ('bi-briefcase', 'Briefcase'),
        ('bi-graph-up-arrow', 'Investment'),
        ('bi-cart3', 'Shopping'),
        ('bi-cup-hot', 'Food'),
        ('bi-bus-front', 'Transport'),
        ('bi-film', 'Entertainment'),
        ('bi-book', 'Education'),
        ('bi-house', 'Housing'),
        ('bi-heart-pulse', 'Health'),
        ('bi-phone', 'Bills'),
        ('bi-gift', 'Gift'),
        ('bi-three-dots', 'Other'),
    ]

    COLOR_CHOICES = [
        ('#6366f1', 'Indigo'), ('#f59e0b', 'Amber'), ('#10b981', 'Emerald'),
        ('#ef4444', 'Red'), ('#3b82f6', 'Blue'), ('#8b5cf6', 'Violet'),
        ('#ec4899', 'Pink'), ('#14b8a6', 'Teal'), ('#f97316', 'Orange'),
        ('#84cc16', 'Lime'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='categories')
    name = models.CharField(max_length=100)
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    icon = models.CharField(max_length=50, default='bi-three-dots')
    color = models.CharField(max_length=10, default='#6366f1')
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Categories'
        unique_together = ['user', 'name', 'type']
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.type})"


class Transaction(models.Model):
    INCOME = 'income'
    EXPENSE = 'expense'
    TYPE_CHOICES = [(INCOME, 'Income'), (EXPENSE, 'Expense')]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='transactions')
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField(default=timezone.now)
    description = models.CharField(max_length=255, blank=True)
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"{self.type.capitalize()} - ₹{self.amount} ({self.date})"

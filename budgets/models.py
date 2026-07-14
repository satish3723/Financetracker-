from django.db import models
from django.contrib.auth.models import User
from transactions.models import Category
from django.utils import timezone


class Budget(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='budgets')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='budgets')
    amount_limit = models.DecimalField(max_digits=12, decimal_places=2)
    month = models.IntegerField()
    year = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'category', 'month', 'year']
        ordering = ['-year', '-month']

    def __str__(self):
        return f"{self.category.name} - {self.month}/{self.year} (₹{self.amount_limit})"

    def get_spent(self):
        from transactions.models import Transaction
        from django.db.models import Sum
        result = Transaction.objects.filter(
            user=self.user,
            category=self.category,
            type='expense',
            date__month=self.month,
            date__year=self.year
        ).aggregate(total=Sum('amount'))
        return result['total'] or 0

    def get_percentage(self):
        spent = self.get_spent()
        if self.amount_limit > 0:
            return min(int((spent / self.amount_limit) * 100), 100)
        return 0

    def get_status(self):
        pct = self.get_percentage()
        if pct >= 100:
            return 'danger'
        elif pct >= 80:
            return 'warning'
        return 'safe'

    def get_remaining(self):
        return max(self.amount_limit - self.get_spent(), 0)

from django.db import models
from django.contrib.auth.models import User


class Insight(models.Model):
    TYPE_CHOICES = [
        ('overspending', 'Overspending Alert'),
        ('saving', 'Saving Suggestion'),
        ('pattern', 'Spending Pattern'),
        ('income', 'Income Growth'),
        ('budget', 'Budget Recommendation'),
        ('positive', 'Positive Achievement'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='insights')
    insight_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    category = models.CharField(max_length=100, blank=True)
    percentage_change = models.FloatField(null=True, blank=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.title}"

    def get_icon(self):
        icons = {
            'overspending': 'bi-exclamation-triangle-fill',
            'saving': 'bi-piggy-bank-fill',
            'pattern': 'bi-bar-chart-fill',
            'income': 'bi-graph-up-arrow',
            'budget': 'bi-clipboard-check-fill',
            'positive': 'bi-trophy-fill',
        }
        return icons.get(self.insight_type, 'bi-lightbulb-fill')

    def get_color_class(self):
        colors = {
            'overspending': 'danger',
            'saving': 'success',
            'pattern': 'info',
            'income': 'primary',
            'budget': 'warning',
            'positive': 'success',
        }
        return colors.get(self.insight_type, 'primary')

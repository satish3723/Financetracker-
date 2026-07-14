from django import forms
from .models import Budget
from transactions.models import Category
from django.utils import timezone
import datetime


class BudgetForm(forms.ModelForm):
    month = forms.ChoiceField(choices=[(i, datetime.date(2000, i, 1).strftime('%B')) for i in range(1, 13)],
                               widget=forms.Select(attrs={'class': 'form-select'}))
    year = forms.IntegerField(
        min_value=2020, max_value=2030,
        widget=forms.NumberInput(attrs={'class': 'form-control'}),
        initial=timezone.now().year
    )

    class Meta:
        model = Budget
        fields = ['category', 'amount_limit', 'month', 'year']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'amount_limit': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'Budget limit'}),
        }

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = Category.objects.filter(user=user, type='expense')
        self.fields['month'].initial = timezone.now().month

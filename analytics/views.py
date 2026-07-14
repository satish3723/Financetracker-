from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Sum
from django.utils import timezone
from transactions.models import Transaction, Category
import datetime
import json


@login_required
def analytics_dashboard(request):
    return render(request, 'analytics/dashboard.html')


@login_required
def spending_by_category(request):
    """Pie chart data: expense breakdown by category for current month."""
    now = timezone.now()
    month = int(request.GET.get('month', now.month))
    year = int(request.GET.get('year', now.year))

    data = (
        Transaction.objects.filter(user=request.user, type='expense', date__month=month, date__year=year)
        .values('category__name', 'category__color')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )

    return JsonResponse({
        'labels': [d['category__name'] or 'Uncategorized' for d in data],
        'values': [float(d['total']) for d in data],
        'colors': [d['category__color'] or '#6366f1' for d in data],
    })


@login_required
def monthly_income_expense(request):
    """Bar chart: last 6 months income vs expense."""
    now = timezone.now()
    labels, incomes, expenses = [], [], []

    for i in range(5, -1, -1):
        date = now - datetime.timedelta(days=i * 30)
        m, y = date.month, date.year
        labels.append(date.strftime('%b %Y'))
        inc = Transaction.objects.filter(user=request.user, type='income', date__month=m, date__year=y).aggregate(total=Sum('amount'))['total'] or 0
        exp = Transaction.objects.filter(user=request.user, type='expense', date__month=m, date__year=y).aggregate(total=Sum('amount'))['total'] or 0
        incomes.append(float(inc))
        expenses.append(float(exp))

    return JsonResponse({'labels': labels, 'incomes': incomes, 'expenses': expenses})


@login_required
def savings_trend(request):
    """Line chart: monthly savings over last 6 months."""
    now = timezone.now()
    labels, savings = [], []

    for i in range(5, -1, -1):
        date = now - datetime.timedelta(days=i * 30)
        m, y = date.month, date.year
        labels.append(date.strftime('%b %Y'))
        inc = Transaction.objects.filter(user=request.user, type='income', date__month=m, date__year=y).aggregate(total=Sum('amount'))['total'] or 0
        exp = Transaction.objects.filter(user=request.user, type='expense', date__month=m, date__year=y).aggregate(total=Sum('amount'))['total'] or 0
        savings.append(float(inc - exp))

    return JsonResponse({'labels': labels, 'savings': savings})


@login_required
def expense_trend(request):
    """Line chart: daily expenses for current month."""
    now = timezone.now()
    month = int(request.GET.get('month', now.month))
    year = int(request.GET.get('year', now.year))

    import calendar
    days_in_month = calendar.monthrange(year, month)[1]
    labels = list(range(1, days_in_month + 1))
    values = []

    for day in labels:
        try:
            date = datetime.date(year, month, day)
            total = Transaction.objects.filter(
                user=request.user, type='expense', date=date
            ).aggregate(total=Sum('amount'))['total'] or 0
            values.append(float(total))
        except:
            values.append(0)

    return JsonResponse({'labels': [str(d) for d in labels], 'values': values})

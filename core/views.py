from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.utils import timezone
from transactions.models import Transaction, Category
from budgets.models import Budget
from ai_insights.models import Insight
import datetime


def landing(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'landing.html')


@login_required
def dashboard(request):
    now = timezone.now()
    month, year = now.month, now.year

    # Summary stats
    curr_month_txns = Transaction.objects.filter(user=request.user, date__month=month, date__year=year)
    total_income = curr_month_txns.filter(type='income').aggregate(t=Sum('amount'))['t'] or 0
    total_expense = curr_month_txns.filter(type='expense').aggregate(t=Sum('amount'))['t'] or 0
    total_savings = total_income - total_expense

    # All time balance
    all_income = Transaction.objects.filter(user=request.user, type='income').aggregate(t=Sum('amount'))['t'] or 0
    all_expense = Transaction.objects.filter(user=request.user, type='expense').aggregate(t=Sum('amount'))['t'] or 0
    total_balance = all_income - all_expense

    # Previous month for % change
    prev = now - datetime.timedelta(days=30)
    prev_income = Transaction.objects.filter(user=request.user, type='income', date__month=prev.month, date__year=prev.year).aggregate(t=Sum('amount'))['t'] or 0
    prev_expense = Transaction.objects.filter(user=request.user, type='expense', date__month=prev.month, date__year=prev.year).aggregate(t=Sum('amount'))['t'] or 0

    income_change = round(((total_income - prev_income) / prev_income * 100), 1) if prev_income else 0
    expense_change = round(((total_expense - prev_expense) / prev_expense * 100), 1) if prev_expense else 0

    # Recent transactions (last 8)
    recent_txns = Transaction.objects.filter(user=request.user).select_related('category')[:8]

    # Budget alerts
    budgets = Budget.objects.filter(user=request.user, month=month, year=year)
    budget_alerts = [b for b in budgets if b.get_status() in ['warning', 'danger']]

    # Latest AI insights (top 3)
    latest_insights = Insight.objects.filter(user=request.user)[:3]

    context = {
        'total_balance': total_balance,
        'total_income': total_income,
        'total_expense': total_expense,
        'total_savings': total_savings,
        'income_change': income_change,
        'expense_change': expense_change,
        'recent_txns': recent_txns,
        'budget_alerts': budget_alerts,
        'latest_insights': latest_insights,
        'month_name': now.strftime('%B %Y'),
    }
    return render(request, 'dashboard.html', context)

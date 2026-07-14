from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Budget
from .forms import BudgetForm
import datetime


@login_required
def budget_list(request):
    now = timezone.now()
    month = int(request.GET.get('month', now.month))
    year = int(request.GET.get('year', now.year))

    budgets = Budget.objects.filter(user=request.user, month=month, year=year)
    months = [(i, datetime.date(2000, i, 1).strftime('%B')) for i in range(1, 13)]
    years = range(2022, 2028)

    total_budget = sum(b.amount_limit for b in budgets)
    total_spent = sum(b.get_spent() for b in budgets)

    context = {
        'budgets': budgets,
        'month': month,
        'year': year,
        'months': months,
        'years': years,
        'total_budget': total_budget,
        'total_spent': total_spent,
        'month_name': datetime.date(2000, month, 1).strftime('%B'),
    }
    return render(request, 'budgets/list.html', context)


@login_required
def add_budget(request):
    if request.method == 'POST':
        form = BudgetForm(request.user, request.POST)
        if form.is_valid():
            budget = form.save(commit=False)
            budget.user = request.user
            try:
                budget.save()
                messages.success(request, f'Budget for "{budget.category.name}" set successfully!')
            except Exception:
                messages.error(request, 'A budget for this category and month already exists.')
            return redirect('budget_list')
    else:
        form = BudgetForm(request.user)
    return render(request, 'budgets/add_budget.html', {'form': form})


@login_required
def edit_budget(request, pk):
    budget = get_object_or_404(Budget, pk=pk, user=request.user)
    if request.method == 'POST':
        form = BudgetForm(request.user, request.POST, instance=budget)
        if form.is_valid():
            form.save()
            messages.success(request, 'Budget updated!')
            return redirect('budget_list')
    else:
        form = BudgetForm(request.user, instance=budget)
    return render(request, 'budgets/edit_budget.html', {'form': form, 'budget': budget})


@login_required
def delete_budget(request, pk):
    budget = get_object_or_404(Budget, pk=pk, user=request.user)
    if request.method == 'POST':
        budget.delete()
        messages.success(request, 'Budget deleted.')
        return redirect('budget_list')
    return render(request, 'budgets/confirm_delete.html', {'budget': budget})

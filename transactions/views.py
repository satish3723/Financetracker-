from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
import datetime
from .models import Transaction, Category
from .forms import TransactionForm, CategoryForm


def create_default_categories(user):
    """Create default categories for a new user."""
    defaults = [
        # Income
        {'name': 'Salary', 'type': 'income', 'icon': 'bi-briefcase', 'color': '#10b981'},
        {'name': 'Freelancing', 'type': 'income', 'icon': 'bi-laptop', 'color': '#3b82f6'},
        {'name': 'Business', 'type': 'income', 'icon': 'bi-shop', 'color': '#6366f1'},
        {'name': 'Investments', 'type': 'income', 'icon': 'bi-graph-up-arrow', 'color': '#f59e0b'},
        {'name': 'Other Income', 'type': 'income', 'icon': 'bi-wallet2', 'color': '#8b5cf6'},
        # Expense
        {'name': 'Food & Dining', 'type': 'expense', 'icon': 'bi-cup-hot', 'color': '#f97316'},
        {'name': 'Transport', 'type': 'expense', 'icon': 'bi-bus-front', 'color': '#3b82f6'},
        {'name': 'Shopping', 'type': 'expense', 'icon': 'bi-cart3', 'color': '#ec4899'},
        {'name': 'Entertainment', 'type': 'expense', 'icon': 'bi-film', 'color': '#8b5cf6'},
        {'name': 'Education', 'type': 'expense', 'icon': 'bi-book', 'color': '#6366f1'},
        {'name': 'Housing', 'type': 'expense', 'icon': 'bi-house', 'color': '#14b8a6'},
        {'name': 'Health', 'type': 'expense', 'icon': 'bi-heart-pulse', 'color': '#ef4444'},
        {'name': 'Bills & Utilities', 'type': 'expense', 'icon': 'bi-phone', 'color': '#f59e0b'},
        {'name': 'Other Expense', 'type': 'expense', 'icon': 'bi-three-dots', 'color': '#6b7280'},
    ]
    for d in defaults:
        Category.objects.get_or_create(user=user, name=d['name'], type=d['type'],
                                       defaults={'icon': d['icon'], 'color': d['color'], 'is_default': True})


@login_required
def transaction_list(request):
    create_default_categories(request.user)
    txns = Transaction.objects.filter(user=request.user)

    # Filters
    type_filter = request.GET.get('type', '')
    category_filter = request.GET.get('category', '')
    month_filter = request.GET.get('month', '')
    search = request.GET.get('search', '')

    if type_filter:
        txns = txns.filter(type=type_filter)
    if category_filter:
        txns = txns.filter(category_id=category_filter)
    if month_filter:
        try:
            year, month = month_filter.split('-')
            txns = txns.filter(date__year=year, date__month=month)
        except:
            pass
    if search:
        txns = txns.filter(Q(description__icontains=search) | Q(note__icontains=search))

    paginator = Paginator(txns, 15)
    page = paginator.get_page(request.GET.get('page'))
    categories = Category.objects.filter(user=request.user)

    context = {
        'page_obj': page,
        'categories': categories,
        'type_filter': type_filter,
        'category_filter': category_filter,
        'month_filter': month_filter,
        'search': search,
    }
    return render(request, 'transactions/list.html', context)


@login_required
def add_income(request):
    create_default_categories(request.user)
    if request.method == 'POST':
        form = TransactionForm(request.user, 'income', request.POST)
        if form.is_valid():
            txn = form.save(commit=False)
            txn.user = request.user
            txn.type = 'income'
            txn.save()
            messages.success(request, f'Income of ₹{txn.amount} added successfully!')
            return redirect('transaction_list')
    else:
        form = TransactionForm(request.user, 'income')
    return render(request, 'transactions/add_income.html', {'form': form})


@login_required
def add_expense(request):
    create_default_categories(request.user)
    if request.method == 'POST':
        form = TransactionForm(request.user, 'expense', request.POST)
        if form.is_valid():
            txn = form.save(commit=False)
            txn.user = request.user
            txn.type = 'expense'
            txn.save()
            messages.success(request, f'Expense of ₹{txn.amount} added successfully!')
            return redirect('transaction_list')
    else:
        form = TransactionForm(request.user, 'expense')
    return render(request, 'transactions/add_expense.html', {'form': form})


@login_required
def edit_transaction(request, pk):
    txn = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == 'POST':
        form = TransactionForm(request.user, txn.type, request.POST, instance=txn)
        if form.is_valid():
            form.save()
            messages.success(request, 'Transaction updated successfully!')
            return redirect('transaction_list')
    else:
        form = TransactionForm(request.user, txn.type, instance=txn)
    return render(request, 'transactions/edit_transaction.html', {'form': form, 'transaction': txn})


@login_required
def delete_transaction(request, pk):
    txn = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == 'POST':
        txn.delete()
        messages.success(request, 'Transaction deleted.')
        return redirect('transaction_list')
    return render(request, 'transactions/confirm_delete.html', {'transaction': txn})


@login_required
def manage_categories(request):
    create_default_categories(request.user)
    income_cats = Category.objects.filter(user=request.user, type='income')
    expense_cats = Category.objects.filter(user=request.user, type='expense')

    if request.method == 'POST':
        cat_type = request.POST.get('cat_type', 'expense')
        form = CategoryForm(request.POST)
        if form.is_valid():
            cat = form.save(commit=False)
            cat.user = request.user
            cat.type = cat_type
            cat.save()
            messages.success(request, f'Category "{cat.name}" created!')
            return redirect('manage_categories')
    else:
        form = CategoryForm()

    return render(request, 'transactions/categories.html', {
        'income_cats': income_cats,
        'expense_cats': expense_cats,
        'form': form,
    })


@login_required
def delete_category(request, pk):
    cat = get_object_or_404(Category, pk=pk, user=request.user)
    if request.method == 'POST':
        cat.delete()
        messages.success(request, f'Category "{cat.name}" deleted.')
        return redirect('manage_categories')
    return render(request, 'transactions/confirm_delete_category.html', {'category': cat})

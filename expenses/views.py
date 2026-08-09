from datetime import date
from dateutil.relativedelta import relativedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.db.models import ProtectedError, Sum
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.core.paginator import Paginator
from django.utils import timezone
from decimal import Decimal

from .forms import CategoryForm, TransactionForm, TransactionFilterForm, BudgetForm
from .models import Category, Transaction, Budget, TransactionType
from .utils import apply_transaction_filters


@login_required
def category_list(request):
    categories = Category.objects.filter(user=request.user)
    return render(request, 'expenses/category_list.html', {'categories': categories})


@login_required
def category_create(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)   # don't hit the DB yet
            category.user = request.user           # attach the owner first
            category.save()
            messages.success(request, f'Category "{category.name}" created.')
            return redirect('expenses:category_list')
    else:
        form = CategoryForm()
    return render(request, 'expenses/category_form.html', {'form': form, 'title': 'Add category'})


@login_required
def category_update(request, pk):
    category = get_object_or_404(Category, pk=pk, user=request.user)
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category updated.')
            return redirect('expenses:category_list')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'expenses/category_form.html', {'form': form, 'title': 'Edit category'})


@login_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk, user=request.user)
    if request.method == 'POST':
        try:
            category.delete()
            messages.success(request, 'Category deleted.')
        except ProtectedError:
            messages.error(request, 'This category has transactions linked to it and can\'t be deleted.')
        return redirect('expenses:category_list')
    return render(request, 'expenses/confirm_delete.html', {
        'object': category, 'title': 'Delete category', 'cancel_url': reverse('expenses:category_list'),
    })

@login_required
def transaction_list(request):
    filter_form = TransactionFilterForm(request.GET or None, user=request.user)
    queryset = Transaction.objects.filter(user=request.user).select_related('category')
    if filter_form.is_valid():
        queryset = apply_transaction_filters(queryset, filter_form.cleaned_data)

    paginator = Paginator(queryset, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'expenses/transaction_list.html', {
        'page_obj': page_obj, 'filter_form': filter_form, 'querystring': request.GET.urlencode(),
    })


@login_required
def transaction_create(request):
    if not Category.objects.filter(user=request.user).exists():
        messages.warning(request, 'Add at least one category before logging a transaction.')
        return redirect('expenses:category_create')

    if request.method == 'POST':
        form = TransactionForm(request.POST, user=request.user)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.user = request.user
            transaction.save()
            messages.success(request, 'Transaction added.')
            return redirect('expenses:transaction_list')
    else:
        form = TransactionForm(user=request.user)
    return render(request, 'expenses/transaction_form.html', {'form': form, 'title': 'Add transaction'})


@login_required
def transaction_update(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == 'POST':
        form = TransactionForm(request.POST, instance=transaction, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Transaction updated.')
            return redirect('expenses:transaction_list')
    else:
        form = TransactionForm(instance=transaction, user=request.user)
    return render(request, 'expenses/transaction_form.html', {'form': form, 'title': 'Edit transaction'})


@login_required
def transaction_delete(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == 'POST':
        transaction.delete()
        messages.success(request, 'Transaction deleted.')
        return redirect('expenses:transaction_list')
    return render(request, 'expenses/confirm_delete.html', {
        'object': transaction, 'title': 'Delete transaction', 'cancel_url': reverse('expenses:transaction_list'),
    })


@login_required
def budget_list(request):
    budgets = Budget.objects.filter(user=request.user).select_related('category')
    return render(request, 'expenses/budget_list.html', {'budgets': budgets})


@login_required
def budget_create(request):
    if request.method == 'POST':
        form = BudgetForm(request.POST, user=request.user)
        if form.is_valid():
            budget = form.save(commit=False)
            budget.user = request.user
            try:
                budget.save()
                messages.success(request, 'Budget saved.')
                return redirect('expenses:budget_list')
            except IntegrityError:
                messages.error(request, 'A budget for that category and month already exists. Edit it instead.')
    else:
        form = BudgetForm(user=request.user)
    return render(request, 'expenses/budget_form.html', {'form': form, 'title': 'Set a budget'})


@login_required
def budget_delete(request, pk):
    budget = get_object_or_404(Budget, pk=pk, user=request.user)
    if request.method == 'POST':
        budget.delete()
        messages.success(request, 'Budget removed.')
        return redirect('expenses:budget_list')
    return render(request, 'expenses/confirm_delete.html', {
        'object': budget, 'title': 'Delete budget', 'cancel_url': reverse('expenses:budget_list'),
    })

@login_required
def dashboard(request):
    today = timezone.now().date()
    try:
        month = int(request.GET.get('month', today.month))
        year = int(request.GET.get('year', today.year))
        current_date = date(year, month, 1)
    except (ValueError, TypeError):
        month = today.month
        year = today.year
        current_date = date(year, month, 1)

    prev_date = current_date - relativedelta(months=1)

    # Current month transactions
    month_qs = Transaction.objects.filter(user=request.user, date__year=year, date__month=month)
    income_total = month_qs.filter(transaction_type=TransactionType.INCOME).aggregate(t=Sum('amount'))['t'] or Decimal('0')
    expense_total = month_qs.filter(transaction_type=TransactionType.EXPENSE).aggregate(t=Sum('amount'))['t'] or Decimal('0')
    balance = income_total - expense_total

    # Previous month transactions
    prev_qs = Transaction.objects.filter(user=request.user, date__year=prev_date.year, date__month=prev_date.month)
    prev_income = prev_qs.filter(transaction_type=TransactionType.INCOME).aggregate(t=Sum('amount'))['t'] or Decimal('0')
    prev_expense = prev_qs.filter(transaction_type=TransactionType.EXPENSE).aggregate(t=Sum('amount'))['t'] or Decimal('0')
    prev_balance = prev_income - prev_expense

    # Month over Month percentage changes
    def calc_pct_change(current, previous):
        if previous > Decimal('0'):
            pct = ((current - previous) / previous) * 100
            return round(float(pct), 1)
        return None

    income_change = calc_pct_change(income_total, prev_income)
    expense_change = calc_pct_change(expense_total, prev_expense)
    balance_change = calc_pct_change(balance, prev_balance) if prev_balance > 0 else None

    # Savings Rate
    if income_total > Decimal('0'):
        savings_rate = float(((income_total - expense_total) / income_total) * 100)
    else:
        savings_rate = 0.0

    if savings_rate >= 20:
        savings_status = "Excellent"
        savings_badge_class = "badge--success"
    elif savings_rate >= 10:
        savings_status = "Good"
        savings_badge_class = "badge--primary"
    else:
        savings_status = "Needs Attention"
        savings_badge_class = "badge--warning"

    # Category breakdown (for Donut Chart & Legend)
    by_category_qs = (month_qs.filter(transaction_type=TransactionType.EXPENSE)
                   .values('category__name', 'category__color', 'category__icon')
                   .annotate(total=Sum('amount')).order_by('-total'))

    chart_labels = [row['category__name'] for row in by_category_qs]
    chart_values = [float(row['total']) for row in by_category_qs]
    chart_colors = [row['category__color'] for row in by_category_qs]

    categories_detail = []
    for row in by_category_qs:
        tot = row['total']
        pct = float((tot / expense_total) * 100) if expense_total > 0 else 0
        categories_detail.append({
            'name': row['category__name'],
            'color': row['category__color'],
            'icon': row['category__icon'] or 'bi-tag',
            'total': tot,
            'percent': round(pct, 1)
        })

    # Budgets Overview
    budgets = Budget.objects.filter(user=request.user, month=month, year=year).select_related('category')
    total_budgeted = Decimal('0')
    total_budgeted_spent = Decimal('0')
    budgets_under_limit = 0
    budgets_exceeded_count = 0
    budget_progress = []

    for budget in budgets:
        total_budgeted += budget.limit_amount
        spent = month_qs.filter(category=budget.category).aggregate(t=Sum('amount'))['t'] or Decimal('0')
        total_budgeted_spent += spent
        percent = float(spent / budget.limit_amount * 100) if budget.limit_amount else 0
        is_over = spent > budget.limit_amount
        if is_over:
            budgets_exceeded_count += 1
        else:
            budgets_under_limit += 1

        budget_progress.append({
            'budget': budget,
            'spent': spent,
            'percent': round(percent, 1),
            'display_percent': min(round(percent, 1), 100),
            'over': is_over,
            'over_amount': spent - budget.limit_amount if is_over else Decimal('0')
        })

    is_overall_over = (total_budgeted_spent > total_budgeted) or (budgets_exceeded_count > 0)
    over_amount = max(Decimal('0'), total_budgeted_spent - total_budgeted) if total_budgeted_spent > total_budgeted else Decimal('0')
    remaining_budget = max(Decimal('0'), total_budgeted - total_budgeted_spent)
    overall_budget_pct = round(float(total_budgeted_spent / total_budgeted * 100), 1) if total_budgeted > 0 else 0.0
    overall_display_pct = min(overall_budget_pct, 100.0)

    recent_transactions = Transaction.objects.filter(user=request.user).select_related('category')[:6]

    month_options = [(i, date(2000, i, 1).strftime('%B')) for i in range(1, 13)]
    year_options = range(today.year - 3, today.year + 2)

    return render(request, 'expenses/dashboard.html', {
        'today': current_date,
        'selected_month': month,
        'selected_year': year,
        'income_total': income_total,
        'expense_total': expense_total,
        'balance': balance,
        'income_change': income_change,
        'expense_change': expense_change,
        'balance_change': balance_change,
        'savings_rate': round(savings_rate, 1),
        'savings_status': savings_status,
        'savings_badge_class': savings_badge_class,
        'chart_labels': chart_labels,
        'chart_values': chart_values,
        'chart_colors': chart_colors,
        'has_chart_data': bool(chart_values),
        'categories_detail': categories_detail,
        'budgets': budgets,
        'total_budgeted': total_budgeted,
        'total_budgeted_spent': total_budgeted_spent,
        'remaining_budget': remaining_budget,
        'overall_budget_pct': overall_budget_pct,
        'overall_display_pct': overall_display_pct,
        'is_overall_over': is_overall_over,
        'over_amount': over_amount,
        'budgets_under_limit': budgets_under_limit,
        'budgets_exceeded_count': budgets_exceeded_count,
        'total_budgets_count': len(budgets),
        'budget_progress': budget_progress,
        'recent_transactions': recent_transactions,
        'month_options': month_options,
        'year_options': year_options,
    })
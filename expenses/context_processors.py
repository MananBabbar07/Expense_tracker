from django.db.models import Sum
from django.utils import timezone
from decimal import Decimal
from .models import Budget, Transaction

def financial_health(request):
    if not request.user.is_authenticated:
        return {}

    today = timezone.now().date()
    try:
        month = int(request.GET.get('month', today.month))
        year = int(request.GET.get('year', today.year))
    except (ValueError, TypeError):
        month = today.month
        year = today.year

    month_qs = Transaction.objects.filter(user=request.user, date__year=year, date__month=month)
    budgets = Budget.objects.filter(user=request.user, month=month, year=year).select_related('category')

    total_budgeted = Decimal('0')
    total_spent = Decimal('0')
    budgets_under_limit = 0
    budgets_exceeded_count = 0

    for budget in budgets:
        total_budgeted += budget.limit_amount
        spent = month_qs.filter(category=budget.category).aggregate(t=Sum('amount'))['t'] or Decimal('0')
        total_spent += spent
        if spent > budget.limit_amount:
            budgets_exceeded_count += 1
        else:
            budgets_under_limit += 1

    is_over_budget = (budgets_exceeded_count > 0) or (total_budgeted > Decimal('0') and total_spent > total_budgeted)
    over_amount = max(Decimal('0'), total_spent - total_budgeted) if total_budgeted > Decimal('0') else Decimal('0')

    if len(budgets) == 0:
        health_status = "No Budgets Set"
        health_sub = "Configure monthly budgets"
        health_state = "neutral"
    elif is_over_budget:
        health_status = "Attention Needed!"
        if budgets_exceeded_count > 0:
            health_sub = f"{budgets_exceeded_count} budget(s) exceeded"
        else:
            health_sub = f"Exceeded by ₹{over_amount:,.2f}"
        health_state = "alert"
    else:
        health_status = "You're on track!"
        health_sub = f"{budgets_under_limit} budgets under limit"
        health_state = "healthy"

    return {
        'financial_health_status': health_status,
        'financial_health_sub': health_sub,
        'financial_health_state': health_state,
        'financial_health_is_over': is_over_budget,
        'budgets_under_limit': budgets_under_limit,
        'budgets_exceeded_count': budgets_exceeded_count,
    }

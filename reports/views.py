import calendar
from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.db.models.functions import TruncMonth
from django.shortcuts import render
from django.utils import timezone
from dateutil.relativedelta import relativedelta

from expenses.models import Transaction, TransactionType


@login_required
def monthly_report(request):
    today = timezone.now().date()
    month = int(request.GET.get('month', today.month))
    year = int(request.GET.get('year', today.year))

    month_qs = Transaction.objects.filter(user=request.user, date__year=year, date__month=month)
    income_total = month_qs.filter(transaction_type=TransactionType.INCOME).aggregate(t=Sum('amount'))['t'] or Decimal('0')
    expense_total = month_qs.filter(transaction_type=TransactionType.EXPENSE).aggregate(t=Sum('amount'))['t'] or Decimal('0')

    by_category = (month_qs.filter(transaction_type=TransactionType.EXPENSE)
                   .values('category__name', 'category__color')
                   .annotate(total=Sum('amount')).order_by('-total'))

    days_in_month = calendar.monthrange(year, month)[1]
    daily_totals = {day: Decimal('0') for day in range(1, days_in_month + 1)}
    for row in month_qs.filter(transaction_type=TransactionType.EXPENSE).values('date').annotate(total=Sum('amount')):
        daily_totals[row['date'].day] = row['total']

    six_months_ago = (timezone.datetime(year, month, 1) - relativedelta(months=5)).date()
    trend_qs = (Transaction.objects.filter(user=request.user, date__gte=six_months_ago)
                .annotate(month_start=TruncMonth('date'))
                .values('month_start', 'transaction_type')
                .annotate(total=Sum('amount')).order_by('month_start'))
    trend_map = {}
    for row in trend_qs:
        key = row['month_start'].strftime('%b %Y')
        trend_map.setdefault(key, {'income': Decimal('0'), 'expense': Decimal('0')})
        if row['transaction_type'] == TransactionType.INCOME:
            trend_map[key]['income'] = row['total']
        else:
            trend_map[key]['expense'] = row['total']

    context = {
        'selected_month': month,
        'selected_year': year,
        'income_total': income_total,
        'expense_total': expense_total,
        'balance': income_total - expense_total,
        'category_labels': [row['category__name'] for row in by_category],
        'category_values': [float(row['total']) for row in by_category],
        'category_colors': [row['category__color'] for row in by_category],
        'has_category_data': bool(by_category),
        'daily_labels': list(daily_totals.keys()),
        'daily_values': [float(v) for v in daily_totals.values()],
        'trend_labels': list(trend_map.keys()),
        'trend_income': [float(v['income']) for v in trend_map.values()],
        'trend_expense': [float(v['expense']) for v in trend_map.values()],
        'month_options': [(i, i) for i in range(1, 13)],
        'year_options': range(today.year - 4, today.year + 1),
    }
    return render(request, 'reports/monthly_report.html', context)
from datetime import date
from decimal import Decimal
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from expenses.models import Category, Transaction, Budget, TransactionType

User = get_user_model()

class ExpenseTrackerViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='nandini', email='nandini@example.com', password='password123')
        self.client.login(username='nandini', password='password123')

        self.salary_cat = Category.objects.create(
            user=self.user, name='Salary', category_type=TransactionType.INCOME, color='#059669', icon='bi-wallet2'
        )
        self.food_cat = Category.objects.create(
            user=self.user, name='Food', category_type=TransactionType.EXPENSE, color='#DC2626', icon='bi-egg-fried'
        )

        today = date.today()
        # Income transaction
        Transaction.objects.create(
            user=self.user, category=self.salary_cat, amount=Decimal('30000.00'),
            transaction_type=TransactionType.INCOME, description='Monthly Salary', date=today
        )
        # Expense transaction
        Transaction.objects.create(
            user=self.user, category=self.food_cat, amount=Decimal('6150.00'),
            transaction_type=TransactionType.EXPENSE, description='Groceries', date=today
        )
        # Budget
        Budget.objects.create(
            user=self.user, category=self.food_cat, month=today.month, year=today.year, limit_amount=Decimal('8000.00')
        )

    def test_dashboard_view(self):
        response = self.client.get(reverse('expenses:dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Welcome back, nandini')
        self.assertEqual(response.context['income_total'], Decimal('30000.00'))
        self.assertEqual(response.context['expense_total'], Decimal('6150.00'))
        self.assertEqual(response.context['balance'], Decimal('23850.00'))
        self.assertAlmostEqual(response.context['savings_rate'], 79.5, places=1)

    def test_category_list_view(self):
        response = self.client.get(reverse('expenses:category_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Salary')
        self.assertContains(response, 'Food')

    def test_transaction_list_view(self):
        response = self.client.get(reverse('expenses:transaction_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Groceries')
        self.assertContains(response, 'Monthly Salary')

    def test_budget_list_view(self):
        response = self.client.get(reverse('expenses:budget_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Food')

    def test_monthly_report_view(self):
        response = self.client.get(reverse('reports:monthly'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Financial Report')


from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator

class TransactionType(models.TextChoices):
    INCOME = 'IN', 'Income'
    EXPENSE = 'EX', 'Expense'

class Category(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,related_name='categories')
    name = models.CharField(max_length=100)
    category_type = models.CharField(max_length=2, choices=TransactionType.choices,default=TransactionType.EXPENSE)
    color = models.CharField(max_length=7, default='#1F6F5C',help_text="hex color used in charts")
    icon = models.CharField(max_length=40, default='bi-tag', help_text="Bootstrap Icons class name")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        unique_together = ('user', 'name', 'category_type')
        verbose_name_plural = 'Categories'


    def __str__(self):
        return self.name

class Transaction(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,related_name='transactions')
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='transactions')
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0.01)])
    transaction_type = models.CharField(max_length=2, choices=TransactionType.choices)
    description = models.CharField(max_length=200,blank=True)
    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_recurring = models.BooleanField(default=False,help_text="Repeats every month (informational tag)")

    class Meta:
        ordering = ['-date', '-created_at']
        indexes = [
            models.Index(fields=['user', 'date']),
            models.Index(fields=['user', 'transaction_type']),
        ]

    def __str__(self):
        sign = '+' if self.transaction_type == TransactionType.INCOME else '-'
        return f"{sign}{self.amount} - {self.category.name}"

    @property
    def signed_amount(self):
        return self.amount if self.transaction_type == TransactionType.INCOME else -self.amount


class Budget(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='budgets')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='budgets',
                                 limit_choices_to={'category_type': TransactionType.EXPENSE})
    month = models.PositiveSmallIntegerField()
    year = models.PositiveSmallIntegerField()
    limit_amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(1)])

    class Meta:
        ordering = ['-year', '-month']
        unique_together = ('user', 'category', 'month', 'year')

    def __str__(self):
        return f'{self.category.name} budget {self.month}/{self.year}'
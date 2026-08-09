from django import forms
from .models import Category, TransactionType
from django.utils import timezone
from .models import Category, Transaction
from .models import Budget, TransactionType

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ('name', 'category_type', 'color', 'icon')
        widgets = {
            'name': forms.TextInput(attrs={'class': 'field__input'}),
            'category_type': forms.Select(attrs={'class': 'field__input'}),
            'color': forms.TextInput(attrs={'class': 'field__input', 'type': 'color'}),
            'icon': forms.TextInput(attrs={'class': 'field__input'}),
        }

class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ('transaction_type', 'category', 'amount', 'description', 'date', 'is_recurring')
        widgets = {
            'transaction_type': forms.Select(attrs={'class': 'field__input'}),
            'category': forms.Select(attrs={'class': 'field__input'}),
            'amount': forms.NumberInput(attrs={'class': 'field__input', 'step': '0.01'}),
            'description': forms.TextInput(attrs={'class': 'field__input'}),
            'date': forms.DateInput(attrs={'class': 'field__input', 'type': 'date'}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.initial.get('date') and not self.instance.pk:
            self.initial['date'] = timezone.now().date()
        if user is not None:
            self.fields['category'].queryset = Category.objects.filter(user=user, is_active=True)

    def clean(self):
        cleaned = super().clean()
        category = cleaned.get('category')
        t_type = cleaned.get('transaction_type')
        if category and t_type and category.category_type != t_type:
            self.add_error('category', 'This category does not match the selected transaction type.')
        return cleaned


class TransactionFilterForm(forms.Form):
    transaction_type = forms.ChoiceField(
        choices=[('', 'All types'), *TransactionType.choices], required=False,
        widget=forms.Select(attrs={'class': 'field__input field__input--sm'}))
    category = forms.ModelChoiceField(
        queryset=Category.objects.none(), required=False, empty_label='All categories',
        widget=forms.Select(attrs={'class': 'field__input field__input--sm'}))
    date_from = forms.DateField(
        required=False, widget=forms.DateInput(attrs={'class': 'field__input field__input--sm', 'type': 'date'}))
    date_to = forms.DateField(
        required=False, widget=forms.DateInput(attrs={'class': 'field__input field__input--sm', 'type': 'date'}))
    q = forms.CharField(
        required=False, label='Search',
        widget=forms.TextInput(attrs={'class': 'field__input field__input--sm', 'placeholder': 'Search description…'}))

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields['category'].queryset = Category.objects.filter(user=user)

class BudgetForm(forms.ModelForm):
    class Meta:
        model = Budget
        fields = ('category', 'month', 'year', 'limit_amount')
        widgets = {
            'category': forms.Select(attrs={'class': 'field__input'}),
            'month': forms.NumberInput(attrs={'class': 'field__input'}),
            'year': forms.NumberInput(attrs={'class': 'field__input'}),
            'limit_amount': forms.NumberInput(attrs={'class': 'field__input'}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields['category'].queryset = Category.objects.filter(
                user=user, category_type=TransactionType.EXPENSE, is_active=True)
        if not self.instance.pk:
            now = timezone.now()
            self.fields['month'].initial = now.month
            self.fields['year'].initial = now.year
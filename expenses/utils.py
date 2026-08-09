def apply_transaction_filters(queryset, data):
    """Applies the same filter logic wherever transactions need to be filtered."""
    if data.get('transaction_type'):
        queryset = queryset.filter(transaction_type=data['transaction_type'])
    if data.get('category'):
        queryset = queryset.filter(category=data['category'])
    if data.get('date_from'):
        queryset = queryset.filter(date__gte=data['date_from'])
    if data.get('date_to'):
        queryset = queryset.filter(date__lte=data['date_to'])
    if data.get('q'):
        queryset = queryset.filter(description__icontains=data['q'])
    return queryset
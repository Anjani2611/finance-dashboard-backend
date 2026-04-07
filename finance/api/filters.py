from django_filters import rest_framework as filters
from finance.models import FinancialRecord


class FinancialRecordFilter(filters.FilterSet):
    date_from = filters.DateFilter(field_name='date', lookup_expr='gte')
    date_to = filters.DateFilter(field_name='date', lookup_expr='lte')
    category = filters.NumberFilter(field_name='category_id')
    type = filters.CharFilter(field_name='type')

    class Meta:
        model = FinancialRecord
        fields = ['type', 'category']
from datetime import date
from typing import Optional, Dict, Any

from django.db.models import Sum, Q

from finance.models import FinancialRecord


def _base_qs(user, from_date: Optional[date] = None, to_date: Optional[date] = None):
    qs = FinancialRecord.objects.filter(is_deleted=False)

    if not user.is_admin():
        qs = qs.filter(user=user)

    if from_date:
        qs = qs.filter(date__gte=from_date)
    if to_date:
        qs = qs.filter(date__lte=to_date)

    return qs


def summary(user, from_date: Optional[date] = None, to_date: Optional[date] = None) -> Dict[str, Any]:
    qs = _base_qs(user, from_date, to_date)

    aggregates = qs.aggregate(
        total_income=Sum('amount', filter=Q(type=FinancialRecord.Type.INCOME)),
        total_expense=Sum('amount', filter=Q(type=FinancialRecord.Type.EXPENSE)),
    )

    total_income = aggregates['total_income'] or 0
    total_expense = aggregates['total_expense'] or 0

    return {
        'total_income': total_income,
        'total_expense': total_expense,
        'net_balance': total_income - total_expense,
    }


def category_totals(user, from_date: Optional[date] = None, to_date: Optional[date] = None):
    qs = _base_qs(user, from_date, to_date)
    return list(
        qs.values('category__id', 'category__name')
          .annotate(
              total_income=Sum('amount', filter=Q(type=FinancialRecord.Type.INCOME)),
              total_expense=Sum('amount', filter=Q(type=FinancialRecord.Type.EXPENSE)),
          )
    )    
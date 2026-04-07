from django.urls import path
from rest_framework.routers import DefaultRouter

from finance.api.views import (
    FinancialRecordViewSet,
    CategoryViewSet,
    DashboardSummaryView,
    DashboardCategoryTotalsView,
)

router = DefaultRouter()
router.register('records', FinancialRecordViewSet, basename='record')
router.register('categories', CategoryViewSet, basename='category')

urlpatterns = router.urls + [
    path('dashboard/summary/', DashboardSummaryView.as_view(), name='dashboard-summary'),
    path('dashboard/category-totals/', DashboardCategoryTotalsView.as_view(), name='dashboard-category-totals'),
]
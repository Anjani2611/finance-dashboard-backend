from datetime import datetime

from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from finance.models import FinancialRecord, Category
from finance.api.serializers import FinancialRecordSerializer, CategorySerializer
from accounts.api.permissions import IsAuthenticatedAndActive, RecordPermission
from finance.api.filters import FinancialRecordFilter
from finance.services import analytics


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]


class FinancialRecordViewSet(viewsets.ModelViewSet):
    serializer_class = FinancialRecordSerializer
    permission_classes = [IsAuthenticated, RecordPermission]
    filterset_class = FinancialRecordFilter

    def get_queryset(self):
        user = self.request.user
        qs = FinancialRecord.objects.filter(is_deleted=False)
        if user.is_admin():
            return qs
        return qs.filter(user=user)

    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.save(update_fields=['is_deleted'])


class DashboardSummaryView(APIView):
    permission_classes = [IsAuthenticatedAndActive]

    def get(self, request, format=None):
        from_str = request.query_params.get('from')
        to_str = request.query_params.get('to')

        from_date = datetime.strptime(from_str, '%Y-%m-%d').date() if from_str else None
        to_date = datetime.strptime(to_str, '%Y-%m-%d').date() if to_str else None

        data = analytics.summary(request.user, from_date, to_date)
        return Response(data, status=status.HTTP_200_OK)


class DashboardCategoryTotalsView(APIView):
    permission_classes = [IsAuthenticatedAndActive]

    def get(self, request, format=None):
        from_str = request.query_params.get('from')
        to_str = request.query_params.get('to')

        from_date = datetime.strptime(from_str, '%Y-%m-%d').date() if from_str else None
        to_date = datetime.strptime(to_str, '%Y-%m-%d').date() if to_str else None

        data = analytics.category_totals(request.user, from_date, to_date)
        return Response(data, status=status.HTTP_200_OK)
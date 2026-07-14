from django.urls import path
from . import views

urlpatterns = [
    path('', views.analytics_dashboard, name='analytics_dashboard'),
    path('api/spending-by-category/', views.spending_by_category, name='api_spending_by_category'),
    path('api/monthly-income-expense/', views.monthly_income_expense, name='api_monthly_income_expense'),
    path('api/savings-trend/', views.savings_trend, name='api_savings_trend'),
    path('api/expense-trend/', views.expense_trend, name='api_expense_trend'),
]

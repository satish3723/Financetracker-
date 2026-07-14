from django.urls import path
from . import views

urlpatterns = [
    path('', views.report_view, name='reports'),
    path('export/excel/', views.export_excel, name='export_excel'),
    path('export/pdf/', views.export_pdf, name='export_pdf'),
]

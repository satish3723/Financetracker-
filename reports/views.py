from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.db.models import Sum
from django.utils import timezone
from transactions.models import Transaction, Category
import datetime
import io
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment


def get_report_data(user, period='monthly', month=None, year=None):
    now = timezone.now()
    month = month or now.month
    year = year or now.year

    if period == 'daily':
        today = datetime.date.today()
        txns = Transaction.objects.filter(user=user, date=today)
        period_label = today.strftime('%d %B %Y')
    elif period == 'weekly':
        today = datetime.date.today()
        start = today - datetime.timedelta(days=today.weekday())
        end = start + datetime.timedelta(days=6)
        txns = Transaction.objects.filter(user=user, date__range=[start, end])
        period_label = f"{start.strftime('%d %b')} - {end.strftime('%d %b %Y')}"
    elif period == 'annual':
        txns = Transaction.objects.filter(user=user, date__year=year)
        period_label = str(year)
    else:  # monthly
        txns = Transaction.objects.filter(user=user, date__month=month, date__year=year)
        period_label = datetime.date(year, month, 1).strftime('%B %Y')

    total_income = txns.filter(type='income').aggregate(t=Sum('amount'))['t'] or 0
    total_expense = txns.filter(type='expense').aggregate(t=Sum('amount'))['t'] or 0
    savings = total_income - total_expense

    category_breakdown = (
        txns.values('category__name', 'category__color', 'type')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )

    return {
        'transactions': txns,
        'total_income': total_income,
        'total_expense': total_expense,
        'savings': savings,
        'category_breakdown': category_breakdown,
        'period_label': period_label,
        'period': period,
    }


@login_required
def report_view(request):
    period = request.GET.get('period', 'monthly')
    now = timezone.now()
    month = int(request.GET.get('month', now.month))
    year = int(request.GET.get('year', now.year))

    data = get_report_data(request.user, period, month, year)
    data['months'] = [(i, datetime.date(2000, i, 1).strftime('%B')) for i in range(1, 13)]
    data['years'] = range(2022, 2028)
    data['selected_month'] = month
    data['selected_year'] = year

    return render(request, 'reports/report.html', data)


@login_required
def export_excel(request):
    period = request.GET.get('period', 'monthly')
    now = timezone.now()
    month = int(request.GET.get('month', now.month))
    year = int(request.GET.get('year', now.year))

    data = get_report_data(request.user, period, month, year)
    txns = data['transactions']

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = f"Report - {data['period_label']}"

    # Header styling
    header_fill = PatternFill(start_color='6366F1', end_color='6366F1', fill_type='solid')
    header_font = Font(color='FFFFFF', bold=True)

    headers = ['Date', 'Type', 'Category', 'Description', 'Amount (₹)']
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center')

    # Data rows
    for row, txn in enumerate(txns, 2):
        ws.cell(row=row, column=1, value=str(txn.date))
        ws.cell(row=row, column=2, value=txn.type.capitalize())
        ws.cell(row=row, column=3, value=txn.category.name if txn.category else 'N/A')
        ws.cell(row=row, column=4, value=txn.description)
        ws.cell(row=row, column=5, value=float(txn.amount))

    # Summary rows
    row = txns.count() + 3
    ws.cell(row=row, column=4, value='Total Income').font = Font(bold=True)
    ws.cell(row=row, column=5, value=float(data['total_income'])).font = Font(bold=True, color='10B981')
    ws.cell(row=row+1, column=4, value='Total Expenses').font = Font(bold=True)
    ws.cell(row=row+1, column=5, value=float(data['total_expense'])).font = Font(bold=True, color='EF4444')
    ws.cell(row=row+2, column=4, value='Net Savings').font = Font(bold=True)
    ws.cell(row=row+2, column=5, value=float(data['savings'])).font = Font(bold=True, color='6366F1')

    # Auto-width
    for col in ws.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        ws.column_dimensions[col[0].column_letter].width = max_len + 4

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)

    response = HttpResponse(output.read(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="finance_report_{data["period_label"].replace(" ", "_")}.xlsx"'
    return response


@login_required
def export_pdf(request):
    period = request.GET.get('period', 'monthly')
    now = timezone.now()
    month = int(request.GET.get('month', now.month))
    year = int(request.GET.get('year', now.year))
    data = get_report_data(request.user, period, month, year)
    data['user'] = request.user
    return render(request, 'reports/pdf_report.html', data)

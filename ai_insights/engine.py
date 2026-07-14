"""
AI Spending Insights Engine
Uses Pandas for data analysis and pattern detection.
Scikit-learn for anomaly detection via IsolationForest.
"""
import pandas as pd
import numpy as np
from django.utils import timezone
from django.db.models import Sum
from transactions.models import Transaction, Category
from .models import Insight
import datetime


def generate_insights(user):
    """Main function to generate all insights for a user."""
    Insight.objects.filter(user=user, created_at__date=timezone.now().date()).delete()

    now = timezone.now()
    curr_month, curr_year = now.month, now.year
    prev_date = now - datetime.timedelta(days=30)
    prev_month, prev_year = prev_date.month, prev_date.year

    insights = []

    # --- Load data into pandas ---
    txns_curr = Transaction.objects.filter(user=user, date__month=curr_month, date__year=curr_year)
    txns_prev = Transaction.objects.filter(user=user, date__month=prev_month, date__year=prev_year)

    if not txns_curr.exists():
        return []

    df_curr = pd.DataFrame(list(txns_curr.values('amount', 'type', 'category__name', 'date')))
    df_prev = pd.DataFrame(list(txns_prev.values('amount', 'type', 'category__name', 'date'))) if txns_prev.exists() else pd.DataFrame()

    curr_income = float(df_curr[df_curr['type'] == 'income']['amount'].sum()) if not df_curr.empty else 0
    curr_expense = float(df_curr[df_curr['type'] == 'expense']['amount'].sum()) if not df_curr.empty else 0
    prev_income = float(df_prev[df_prev['type'] == 'income']['amount'].sum()) if not df_prev.empty else 0
    prev_expense = float(df_prev[df_prev['type'] == 'expense']['amount'].sum()) if not df_prev.empty else 0
    curr_savings = curr_income - curr_expense

    # 1. Savings rate insight
    if curr_income > 0:
        savings_rate = (curr_savings / curr_income) * 100
        if savings_rate >= 20:
            insights.append(Insight(
                user=user, insight_type='positive',
                title='Excellent Savings Rate!',
                message=f'You saved {savings_rate:.1f}% of your income this month (₹{curr_savings:,.0f}). Great financial discipline!',
                amount=curr_savings, percentage_change=savings_rate
            ))
        elif savings_rate < 0:
            insights.append(Insight(
                user=user, insight_type='overspending',
                title='Overspending Alert!',
                message=f'You spent ₹{abs(curr_savings):,.0f} more than you earned this month. Review your expenses immediately.',
                amount=abs(curr_savings)
            ))

    # 2. Category-wise overspending vs previous month
    if not df_prev.empty:
        expense_curr = df_curr[df_curr['type'] == 'expense'].groupby('category__name')['amount'].sum()
        expense_prev = df_prev[df_prev['type'] == 'expense'].groupby('category__name')['amount'].sum()

        for cat in expense_curr.index:
            curr_amt = float(expense_curr[cat])
            prev_amt = float(expense_prev.get(cat, 0))
            if prev_amt > 0:
                change_pct = ((curr_amt - prev_amt) / prev_amt) * 100
                if change_pct > 25:
                    suggestions = {
                        'Food & Dining': f'Consider meal prepping or cooking at home to reduce food costs.',
                        'Entertainment': f'Try free entertainment options like parks or streaming bundles.',
                        'Shopping': f'Implement a 24-hour rule before making non-essential purchases.',
                        'Transport': f'Consider carpooling or public transport to reduce commute costs.',
                    }
                    suggestion = suggestions.get(cat, f'Review your {cat} spending habits and set a stricter limit.')
                    insights.append(Insight(
                        user=user, insight_type='overspending',
                        title=f'{cat} Spending Increased',
                        message=f'Your {cat} expenses increased by {change_pct:.1f}% (₹{prev_amt:,.0f} → ₹{curr_amt:,.0f}). {suggestion}',
                        category=cat, percentage_change=change_pct, amount=curr_amt
                    ))
                elif change_pct < -15:
                    saved = prev_amt - curr_amt
                    insights.append(Insight(
                        user=user, insight_type='positive',
                        title=f'Good Job on {cat}!',
                        message=f'You reduced {cat} spending by {abs(change_pct):.1f}% and saved ₹{saved:,.0f} compared to last month.',
                        category=cat, percentage_change=change_pct, amount=saved
                    ))

    # 3. Highest expense category
    if not df_curr[df_curr['type'] == 'expense'].empty:
        top_cat = df_curr[df_curr['type'] == 'expense'].groupby('category__name')['amount'].sum().idxmax()
        top_amt = float(df_curr[df_curr['type'] == 'expense'].groupby('category__name')['amount'].sum().max())
        pct_of_expense = (top_amt / curr_expense * 100) if curr_expense > 0 else 0
        insights.append(Insight(
            user=user, insight_type='pattern',
            title=f'Top Expense: {top_cat}',
            message=f'"{top_cat}" is your highest expense category this month at ₹{top_amt:,.0f} ({pct_of_expense:.1f}% of total expenses).',
            category=top_cat, amount=top_amt, percentage_change=pct_of_expense
        ))

    # 4. Income growth analysis
    if prev_income > 0 and curr_income > 0:
        income_change = ((curr_income - prev_income) / prev_income) * 100
        if income_change > 0:
            insights.append(Insight(
                user=user, insight_type='income',
                title='Income Growth Detected',
                message=f'Your income grew by {income_change:.1f}% compared to last month (₹{prev_income:,.0f} → ₹{curr_income:,.0f}). Consider investing the surplus.',
                percentage_change=income_change, amount=curr_income
            ))

    # 5. Saving suggestions
    if curr_expense > 0 and curr_income > 0:
        to_save = curr_income * 0.2
        can_reduce = curr_expense - (curr_income * 0.8)
        if can_reduce > 0:
            insights.append(Insight(
                user=user, insight_type='saving',
                title='Achieve 20% Savings Goal',
                message=f'To save 20% of your income (₹{to_save:,.0f}/month), you need to reduce expenses by ₹{can_reduce:,.0f}. Start with your top spending categories.',
                amount=can_reduce
            ))

    # 6. Anomaly detection using IsolationForest
    try:
        from sklearn.ensemble import IsolationForest
        expense_df = df_curr[df_curr['type'] == 'expense'][['amount']].copy()
        if len(expense_df) >= 5:
            expense_df['amount'] = expense_df['amount'].astype(float)
            clf = IsolationForest(contamination=0.1, random_state=42)
            preds = clf.fit_predict(expense_df[['amount']])
            anomalies = expense_df[preds == -1]
            if not anomalies.empty:
                max_anomaly = float(anomalies['amount'].max())
                insights.append(Insight(
                    user=user, insight_type='pattern',
                    title='Unusual Spending Detected',
                    message=f'AI detected {len(anomalies)} unusually large transactions this month. The highest anomaly was ₹{max_anomaly:,.0f}. Review these transactions for errors or unnecessary spending.',
                    amount=max_anomaly
                ))
    except Exception:
        pass

    # Save all insights
    Insight.objects.bulk_create(insights)
    return insights

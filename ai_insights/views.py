from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Insight
from .engine import generate_insights


@login_required
def insights_view(request):
    if request.method == 'POST' and request.POST.get('action') == 'regenerate':
        generate_insights(request.user)
        messages.success(request, 'AI insights refreshed successfully!')
        return redirect('insights')

    insights = Insight.objects.filter(user=request.user)
    if not insights.exists():
        generate_insights(request.user)
        insights = Insight.objects.filter(user=request.user)

    context = {
        'insights': insights,
        'total': insights.count(),
        'overspending_count': insights.filter(insight_type='overspending').count(),
        'positive_count': insights.filter(insight_type='positive').count(),
        'saving_count': insights.filter(insight_type='saving').count(),
    }
    return render(request, 'ai_insights/insights.html', context)

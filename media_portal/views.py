from datetime import timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import models
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import NotificationSettingForm, RatingForm
from .models import (
    ActivityLog,
    Content,
    DownloadStatus,
    Episode,
    Favorite,
    NotificationSetting,
    Rating,
    SubscriptionPlan,
    UserSubscription,
)


def home(request):
    contents = Content.objects.all().order_by('-created_at')
    return render(request, 'media_portal/home.html', {'contents': contents})


def content_detail(request, slug):
    content = get_object_or_404(Content, slug=slug)
    episodes = content.episodes.all() if content.content_type == Content.SERIES else []
    avg_rating = content.ratings.aggregate(avg=models.Avg('rating'))['avg'] or 0

    user_rating = None
    if request.user.is_authenticated:
        user_rating = Rating.objects.filter(user=request.user, content=content).first()

    if request.method == 'POST' and request.user.is_authenticated:
        rating_form = RatingForm(request.POST, instance=user_rating)
        if rating_form.is_valid():
            rating = rating_form.save(commit=False)
            rating.user = request.user
            rating.content = content
            rating.save()
            messages.success(request, 'امتیاز ثبت شد')
            return redirect('media_portal:content_detail', slug=content.slug)
    else:
        rating_form = RatingForm(instance=user_rating)

    return render(
        request,
        'media_portal/content_detail.html',
        {
            'content': content,
            'episodes': episodes,
            'rating_form': rating_form,
            'avg_rating': round(avg_rating, 2),
        },
    )


@login_required
def favorites(request):
    favorites_qs = Favorite.objects.filter(user=request.user).select_related('content')
    settings_qs = {s.content_id: s for s in NotificationSetting.objects.filter(user=request.user)}

    if request.method == 'POST':
        content_id = request.POST.get('content_id')
        setting = settings_qs.get(int(content_id)) if content_id else None
        form = NotificationSettingForm(request.POST, instance=setting)
        if form.is_valid() and content_id:
            setting = form.save(commit=False)
            setting.user = request.user
            setting.content_id = content_id
            setting.save()
            messages.success(request, 'تنظیمات ذخیره شد')
            return redirect('media_portal:favorites')

    return render(
        request,
        'media_portal/favorites.html',
        {'favorites': favorites_qs, 'settings_map': settings_qs, 'form': NotificationSettingForm()},
    )


@login_required
def subscribe(request):
    plans = SubscriptionPlan.objects.all()
    if request.method == 'POST':
        plan_id = request.POST.get('plan_id')
        plan = get_object_or_404(SubscriptionPlan, id=plan_id)
        start = timezone.now().date()
        end = start + timedelta(days=plan.duration_days)
        UserSubscription.objects.create(
            user=request.user,
            plan=plan,
            start_date=start,
            end_date=end,
            status='active',
        )
        ActivityLog.objects.create(
            actor_type='user', actor_id=request.user.id, action='purchase', details=f'plan={plan.name}'
        )
        messages.success(request, 'اشتراک فعال شد (شبیه‌سازی پرداخت)')
        return redirect('media_portal:profile')
    return render(request, 'media_portal/subscribe.html', {'plans': plans})


@login_required
def profile(request):
    subscription = (
        UserSubscription.objects.filter(user=request.user)
        .order_by('-end_date')
        .first()
    )
    downloads = DownloadStatus.objects.filter(user=request.user).select_related('episode')[:10]
    return render(
        request,
        'media_portal/profile.html',
        {'subscription': subscription, 'downloads': downloads},
    )


def register_auto_downloads(episode):
    favorites = Favorite.objects.filter(content=episode.content)
    for fav in favorites:
        settings_obj, _ = NotificationSetting.objects.get_or_create(user=fav.user, content=fav.content)
        if settings_obj.auto_download_enabled:
            DownloadStatus.objects.create(user=fav.user, episode=episode, status='queued')
            ActivityLog.objects.create(
                actor_type='system',
                actor_id=fav.user.id,
                action='auto_download',
                details=f'episode={episode.id}',
            )
        if settings_obj.sms_enabled:
            ActivityLog.objects.create(
                actor_type='system',
                actor_id=fav.user.id,
                action='sms_notification',
                details=f'episode={episode.id}',
            )

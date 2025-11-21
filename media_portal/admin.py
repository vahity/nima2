from django.contrib import admin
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
    ViewStats,
)


@admin.register(Content)
class ContentAdmin(admin.ModelAdmin):
    list_display = ('title', 'content_type', 'is_premium', 'created_at')
    prepopulated_fields = {'slug': ('title',)}
    search_fields = ('title', 'genres')


@admin.register(Episode)
class EpisodeAdmin(admin.ModelAdmin):
    list_display = ('content', 'season', 'episode_number', 'release_date')
    list_filter = ('content', 'season')


@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'duration_days', 'price', 'created_at')


@admin.register(UserSubscription)
class UserSubscriptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'plan', 'start_date', 'end_date', 'status', 'assigned_by_admin')
    list_filter = ('status',)


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'content')


@admin.register(NotificationSetting)
class NotificationSettingAdmin(admin.ModelAdmin):
    list_display = ('user', 'content', 'auto_download_enabled', 'sms_enabled')


@admin.register(DownloadStatus)
class DownloadStatusAdmin(admin.ModelAdmin):
    list_display = ('user', 'episode', 'status', 'updated_at')
    list_filter = ('status',)


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ('content', 'user', 'rating', 'created_at')


@admin.register(ViewStats)
class ViewStatsAdmin(admin.ModelAdmin):
    list_display = ('content', 'user', 'view_count', 'last_viewed_at')


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ('actor_type', 'action', 'timestamp')
    readonly_fields = ('timestamp',)

from django.conf import settings
from django.db import models
from django.utils import timezone


class SubscriptionPlan(models.Model):
    name = models.CharField(max_length=50, unique=True)
    duration_days = models.PositiveIntegerField()
    price = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'پلن اشتراک'
        verbose_name_plural = 'پلن‌های اشتراک'

    def __str__(self):
        return f"{self.name}"


class Content(models.Model):
    MOVIE = 'movie'
    SERIES = 'series'
    CONTENT_TYPES = [
        (MOVIE, 'فیلم'),
        (SERIES, 'سریال'),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    content_type = models.CharField(max_length=10, choices=CONTENT_TYPES)
    genres = models.CharField(max_length=200, blank=True)
    is_premium = models.BooleanField(default=False)
    cover_image_path = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'محتوا'
        verbose_name_plural = 'محتواها'

    def __str__(self):
        return self.title


class Episode(models.Model):
    content = models.ForeignKey(Content, on_delete=models.CASCADE, related_name='episodes')
    season = models.PositiveIntegerField(default=1)
    episode_number = models.PositiveIntegerField(default=1)
    title = models.CharField(max_length=200)
    video_path = models.CharField(max_length=300)
    release_date = models.DateField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'قسمت'
        verbose_name_plural = 'قسمت‌ها'
        unique_together = ('content', 'season', 'episode_number')
        ordering = ['season', 'episode_number']

    def __str__(self):
        return f"{self.content.title} S{self.season}E{self.episode_number}"


class UserSubscription(models.Model):
    STATUS_CHOICES = [
        ('active', 'فعال'),
        ('expired', 'منقضی'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.SET_NULL, null=True)
    start_date = models.DateField(default=timezone.now)
    end_date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    assigned_by_admin = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'اشتراک کاربر'
        verbose_name_plural = 'اشتراک‌های کاربر'

    def __str__(self):
        return f"{self.user} - {self.plan} ({self.status})"

    @property
    def is_active(self):
        return self.status == 'active' and self.end_date >= timezone.now().date()


class Favorite(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    content = models.ForeignKey(Content, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('user', 'content')
        verbose_name = 'علاقه‌مندی'
        verbose_name_plural = 'علاقه‌مندی‌ها'

    def __str__(self):
        return f"{self.user} ♥ {self.content}"


class NotificationSetting(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    content = models.ForeignKey(Content, on_delete=models.CASCADE)
    auto_download_enabled = models.BooleanField(default=False)
    sms_enabled = models.BooleanField(default=False)

    class Meta:
        unique_together = ('user', 'content')
        verbose_name = 'تنظیمات اعلان'
        verbose_name_plural = 'تنظیمات اعلان'

    def __str__(self):
        return f"اعلان برای {self.user} - {self.content}"


class DownloadStatus(models.Model):
    STATUS_CHOICES = [
        ('queued', 'در صف'),
        ('downloading', 'در حال دانلود'),
        ('success', 'موفق'),
        ('fail', 'ناموفق'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    episode = models.ForeignKey(Episode, on_delete=models.CASCADE)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='queued')
    file_path = models.CharField(max_length=300, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'وضعیت دانلود'
        verbose_name_plural = 'وضعیت‌های دانلود'

    def __str__(self):
        return f"{self.user} - {self.episode} ({self.status})"


class Rating(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    content = models.ForeignKey(Content, on_delete=models.CASCADE, related_name='ratings')
    rating = models.PositiveIntegerField(default=0)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'content')
        verbose_name = 'امتیاز'
        verbose_name_plural = 'امتیازها'

    def __str__(self):
        return f"{self.content} - {self.rating}"


class ViewStats(models.Model):
    content = models.ForeignKey(Content, on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    view_count = models.PositiveIntegerField(default=0)
    last_viewed_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'آمار بازدید'
        verbose_name_plural = 'آمار بازدید'

    def __str__(self):
        return f"{self.content} - {self.view_count}"


class ActivityLog(models.Model):
    actor_type = models.CharField(max_length=20)
    actor_id = models.IntegerField(null=True, blank=True)
    action = models.CharField(max_length=200)
    details = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'لاگ فعالیت'
        verbose_name_plural = 'لاگ فعالیت'

    def __str__(self):
        return f"{self.actor_type}: {self.action}"

from django import forms
from .models import NotificationSetting, Rating


class RatingForm(forms.ModelForm):
    class Meta:
        model = Rating
        fields = ['rating', 'comment']
        labels = {'rating': 'امتیاز', 'comment': 'نظر'}


class NotificationSettingForm(forms.ModelForm):
    class Meta:
        model = NotificationSetting
        fields = ['auto_download_enabled', 'sms_enabled']
        labels = {
            'auto_download_enabled': 'دانلود خودکار',
            'sms_enabled': 'SMS',
        }

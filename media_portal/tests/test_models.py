import datetime
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from media_portal.models import SubscriptionPlan, UserSubscription


class UserSubscriptionTests(TestCase):
    def test_is_active_flag(self):
        user = get_user_model().objects.create(username='u1')
        plan = SubscriptionPlan.objects.create(name='ماهانه', duration_days=30, price=1000)
        today = timezone.now().date()
        sub = UserSubscription.objects.create(
            user=user,
            plan=plan,
            start_date=today,
            end_date=today + datetime.timedelta(days=5),
            status='active',
        )
        self.assertTrue(sub.is_active)

        sub.status = 'expired'
        self.assertFalse(sub.is_active)

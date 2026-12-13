from datetime import timedelta
from unittest.mock import patch

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from subscriptions.models import Subscription
from subscriptions.services import BillingDisabled, create_checkout_session


@override_settings(SUBSCRIPTION_ACCESS_ENFORCED=True, STRIPE_BILLING_ENABLED=True,
                   SUBSCRIPTION_TRIAL_ENABLED=True)
class FreeAccessTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="freeuser")

    def test_expired_android_account_keeps_access(self):
        subscription = self.user.subscription
        self.assertIsNone(subscription.trial_ends_at)
        subscription.status = Subscription.Status.TRIALING
        subscription.trial_ends_at = timezone.now() - timedelta(days=1)
        subscription.save()
        self.assertTrue(subscription.has_product_access)
        self.client.force_login(self.user)
        response = self.client.get(reverse("dashboard:home"), {"platform": "android"})
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "trial-banner")
        self.assertRedirects(self.client.get("/plans/"), reverse("dashboard:home"))

    @patch("subscriptions.services._stripe")
    def test_old_payment_links_cannot_start_billing(self, stripe):
        self.assertRedirects(self.client.get("/plans/"), "/")
        self.client.force_login(self.user)
        for route in ("create_checkout", "billing_portal"):
            self.assertRedirects(self.client.post(reverse("subscriptions:" + route)),
                                 reverse("dashboard:home"))
        with self.assertRaises(BillingDisabled):
            create_checkout_session(user=self.user, plan="PROFESSIONAL",
                                    interval="monthly", success_url="", cancel_url="")
        stripe.assert_not_called()

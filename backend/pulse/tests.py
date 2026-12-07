
from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework.authtoken.models import Token
from django.contrib.auth.models import User

from .models import Caller, Wallet, Listener, Call


class PulseBillingTests(TestCase):

    def setUp(self):
        self.caller = Caller.objects.create(
            phone="+910000000001"
        )

        self.wallet = Wallet.objects.create(
            caller=self.caller,
            balance=Decimal("5.00")
        )

        self.listener = Listener.objects.create(name="Asha")

        self.user = User.objects.create_user(
            username=self.caller.phone
        )

        self.token, _ = Token.objects.get_or_create(
            user=self.user
        )

        self.client = APIClient()
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {self.token.key}"
        )

    def create_call(self):
        self.wallet.balance = Decimal("4.00")
        self.wallet.save()

        return Call.objects.create(
            caller=self.caller,
            listener=self.listener,
            start_time=timezone.now(),
            charged_minutes=1,
            is_active=True
        )

    def test_duplicate_heartbeat_does_not_charge_twice(self):
        call = self.create_call()

        response1 = self.client.post(
            f"/api/calls/{call.id}/heartbeat"
        )

        response2 = self.client.post(
            f"/api/calls/{call.id}/heartbeat"
        )

        self.wallet.refresh_from_db()
        call.refresh_from_db()

        self.assertEqual(response1.status_code, 200)
        self.assertEqual(response2.status_code, 200)
        self.assertEqual(self.wallet.balance, Decimal("4.00"))
        self.assertEqual(call.charged_minutes, 1)
        self.assertTrue(call.is_active)

    def test_call_auto_ends_when_balance_is_zero(self):
        call = self.create_call()

        self.wallet.balance = Decimal("0.00")
        self.wallet.save()

        call.start_time = timezone.now() - timedelta(seconds=61)
        call.save()

        response = self.client.post(
            f"/api/calls/{call.id}/heartbeat"
        )

        self.wallet.refresh_from_db()
        call.refresh_from_db()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.wallet.balance, Decimal("0.00"))
        self.assertEqual(call.charged_minutes, 1)
        self.assertFalse(call.is_active)
        self.assertIsNotNone(call.end_time)

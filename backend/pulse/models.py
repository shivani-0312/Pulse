from django.db import models
from django.utils import timezone


class Caller(models.Model):
    phone = models.CharField(max_length=15, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.phone


class Wallet(models.Model):
    caller = models.OneToOneField(
        Caller,
        on_delete=models.CASCADE,
        related_name="wallet"
    )
    balance = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    def __str__(self):
        return f"{self.caller.phone} - ₹{self.balance}"


class Listener(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Call(models.Model):
    caller = models.ForeignKey(
        Caller,
        on_delete=models.CASCADE
    )
    listener = models.ForeignKey(
        Listener,
        on_delete=models.CASCADE
    )
    start_time = models.DateTimeField(default=timezone.now)
    end_time = models.DateTimeField(null=True, blank=True)
    charged_minutes = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.caller.phone} - {self.listener.name}"

class OtpCode(models.Model):
    phone = models.CharField(max_length=15)
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.phone} - {self.code}"
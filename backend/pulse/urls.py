
from django.urls import path
from . import views

urlpatterns = [
    path("auth/otp/request", views.request_otp, name="request_otp"),
    path("auth/otp/verify", views.verify_otp, name="verify_otp"),
    path("wallet", views.wallet_balance, name="wallet_balance"),
    path("wallet/topups", views.wallet_topup, name="wallet_topup"),
    path("calls", views.start_call, name="start_call"),
    path(
    "calls/<int:call_id>/heartbeat",
    views.call_heartbeat,
    name="call_heartbeat"
),
path(
    "calls/<int:call_id>/end",
    views.end_call,
    name="end_call"
),
path("calls", views.start_call, name="start_call"),
path(
    "calls/<int:call_id>/heartbeat",
    views.call_heartbeat,
    name="call_heartbeat"
),
path(
    "calls/<int:call_id>/end",
    views.end_call,
    name="end_call"
),
]

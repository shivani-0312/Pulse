
import random
from datetime import timedelta
from django.contrib.auth.models import User

from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Caller, OtpCode, Wallet, Listener, Call
from rest_framework.authtoken.models import Token


@api_view(["POST"])
def request_otp(request):
    phone = request.data.get("phone")

    if not phone:
        return Response(
            {"error": "Phone number is required"},
            status=400
        )

    caller = Caller.objects.filter(phone=phone).first()

    if not caller:
        return Response(
            {"error": "Phone number is not registered"},
            status=404
        )

    code = str(random.randint(100000, 999999))
    expires_at = timezone.now() + timedelta(minutes=5)

    OtpCode.objects.create(
        phone=phone,
        code=code,
        expires_at=expires_at
    )

    print(f"Development OTP for {phone}: {code}")

    return Response({
        "message": "OTP generated successfully",
        "dev_otp": code,
        "expires_in": 300
    })


@api_view(["POST"])
def verify_otp(request):
    phone = request.data.get("phone")
    code = request.data.get("code")

    if not phone or not code:
        return Response(
            {"error": "Phone number and OTP are required"},
            status=400
        )

    otp = OtpCode.objects.filter(
        phone=phone,
        code=code,
        is_used=False
    ).order_by("-created_at").first()

    if not otp:
        return Response(
            {"error": "Invalid OTP"},
            status=400
        )

    if timezone.now() > otp.expires_at:
        return Response(
            {"error": "OTP has expired"},
            status=400
        )

    caller = Caller.objects.get(phone=phone)

    otp.is_used = True
    otp.save()

    #token, created = Token.objects.get_or_create(user=caller_user(caller))
    user, created = User.objects.get_or_create(
    username=caller.phone
   )

    token, created = Token.objects.get_or_create(user=user)

    return Response({
        "message": "Login successful",
        "token": token.key,
        "phone": caller.phone
    })

from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import permission_classes


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def wallet_balance(request):
    phone = request.user.username

    caller = Caller.objects.get(phone=phone)
    wallet = caller.wallet

    return Response({
        "phone": phone,
        "balance": str(wallet.balance),
        "currency": "INR"
    })



from decimal import Decimal, InvalidOperation
from django.db import transaction


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def wallet_topup(request):
    amount = request.data.get("amount")

    try:
        amount = Decimal(str(amount))
    except (InvalidOperation, TypeError):
        return Response(
            {"error": "Enter a valid amount"},
            status=400
        )

    if not amount.is_finite() or amount <= 0:
        return Response(
            {"error": "Amount must be greater than zero"},
            status=400
        )

    if amount > Decimal("10000"):
        return Response(
            {"error": "Maximum top-up is ₹10000"},
            status=400
        )

    with transaction.atomic():
       # wallet = request.user.caller.wallet
        caller = Caller.objects.get(phone=request.user.username)
        wallet = caller.wallet
        wallet.balance += amount
        wallet.save()

    return Response({
        "message": "Wallet topped up successfully",
        "added_amount": str(amount),
        "balance": str(wallet.balance),
        "currency": "INR"
    })


from django.db import transaction
from django.utils import timezone
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import permission_classes



@api_view(["POST"])
@permission_classes([IsAuthenticated])
def start_call(request):
    phone = request.user.username

    with transaction.atomic():
        caller = Caller.objects.get(phone=phone)
        wallet = caller.wallet

        # Prevent duplicate active calls
        active_call = Call.objects.filter(
            caller=caller,
            is_active=True
        ).first()

        if active_call:
            return Response({
                "message": "You already have an active call",
                "call_id": active_call.id,
                "balance": str(wallet.balance),
                "is_active": True
            })

        if wallet.balance < 1:
            return Response(
                {"error": "Insufficient wallet balance"},
                status=400
            )

        listener = Listener.objects.get(name="Asha")

        # Charge the first started minute
        wallet.balance -= 1
        wallet.save()

        call = Call.objects.create(
            caller=caller,
            listener=listener,
            charged_minutes=1,
            is_active=True
        )

    return Response({
        "message": "Call started successfully",
        "call_id": call.id,
        "listener": listener.name,
        "balance": str(wallet.balance),
        "charged_minutes": call.charged_minutes,
        "is_active": call.is_active
    })


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def call_heartbeat(request, call_id):
    phone = request.user.username

    with transaction.atomic():
        caller = Caller.objects.get(phone=phone)

        try:
            call = Call.objects.select_for_update().get(
                id=call_id,
                caller=caller
            )
        except Call.DoesNotExist:
            return Response({"error": "Call not found"}, status=404)

        wallet = Wallet.objects.select_for_update().get(caller=caller)

        if not call.is_active:
            return Response({
                "message": "Call has already ended",
                "balance": str(wallet.balance),
                "is_active": False,
                "charged_minutes": call.charged_minutes
            })

        now = timezone.now()

        elapsed_seconds = max(
            0,
            int((now - call.start_time).total_seconds())
        )

        required_minutes = max(
            1,
            (elapsed_seconds + 59) // 60
        )

        auto_ended = False

        while call.charged_minutes < required_minutes:
            if wallet.balance >= 1:
                wallet.balance -= 1
                call.charged_minutes += 1
            else:
                call.is_active = False
                call.end_time = now
                auto_ended = True
                break

        wallet.save()
        call.save()

    return Response({
        "message": "Call automatically ended due to insufficient balance"
                   if auto_ended else "Heartbeat successful",
        "call_id": call.id,
        "elapsed_seconds": elapsed_seconds,
        "charged_minutes": call.charged_minutes,
        "balance": str(wallet.balance),
        "is_active": call.is_active
    })

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def end_call(request, call_id):
    phone = request.user.username

    try:
        caller = Caller.objects.get(phone=phone)
        call = Call.objects.get(id=call_id, caller=caller)
    except (Caller.DoesNotExist, Call.DoesNotExist):
        return Response({"error": "Call not found"}, status=404)

    if call.is_active:
        call.is_active = False
        call.end_time = timezone.now()
        call.save()

    wallet = caller.wallet

    return Response({
        "message": "Call ended successfully",
        "call_id": call.id,
        "balance": str(wallet.balance),
        "charged_minutes": call.charged_minutes,
        "is_active": call.is_active
    })
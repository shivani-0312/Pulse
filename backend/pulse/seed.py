from .models import Caller, Wallet, Listener


def seed_initial_data():
    caller, created = Caller.objects.get_or_create(
        phone="+910000000001"
    )

    Wallet.objects.get_or_create(
        caller=caller,
        defaults={"balance": 0}
    )

    Listener.objects.get_or_create(
        name="Asha"
    )

    print("Pulse initial data created successfully!")
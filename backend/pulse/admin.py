from django.contrib import admin
from .models import Caller, Wallet, Listener, Call

admin.site.register(Caller)
admin.site.register(Wallet)
admin.site.register(Listener)
admin.site.register(Call)
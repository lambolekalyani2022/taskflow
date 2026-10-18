from django.contrib import admin

from .models import Subscription, PaymentSession


class PaymentSessionAdmin(admin.ModelAdmin):
    list_display = ('organization', 'plan', 'status', 'token')


admin.site.register(Subscription)
admin.site.register(PaymentSession, PaymentSessionAdmin)
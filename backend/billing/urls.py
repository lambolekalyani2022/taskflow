from django.urls import path

from .views import CreateCheckoutSessionView, BillingStatusView

urlpatterns = [
    path('checkout/', CreateCheckoutSessionView.as_view(), name='billing-checkout'),
    path('status/', BillingStatusView.as_view(), name='billing-status'),
]
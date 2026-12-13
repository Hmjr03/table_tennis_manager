from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from subscriptions.catalog import PLAN_CATALOG
from subscriptions.models import Subscription
from subscriptions.services import (
    BillingError,
    InvalidWebhook,
    create_billing_portal_session,
    create_checkout_session,
    process_webhook,
)


def plans(request):
    if settings.FREE_ACCESS:
        return redirect("dashboard:home" if request.user.is_authenticated else "home")
    is_android_app = request.GET.get("platform") == "android"
    current_plan = None
    current_subscription = None
    if request.user.is_authenticated:
        current_subscription = Subscription.objects.filter(
            user=request.user
        ).first()
        current_plan = (
            current_subscription.plan
            if current_subscription
            else Subscription.Plan.STARTER
        )

    payment = request.GET.get("payment")
    if payment == "success":
        messages.success(
            request,
            _(
                "Checkout completed. Your subscription will be activated as soon as payment is confirmed."
            ),
        )
    elif payment == "canceled":
        messages.info(
            request,
            _("Checkout canceled. No charge was made."),
        )

    return render(
        request,
        "subscriptions/plans.html",
        {
            "plans": PLAN_CATALOG,
            "current_plan": current_plan,
            "current_subscription": current_subscription,
            "billing_enabled": settings.STRIPE_BILLING_ENABLED,
            "is_android_app": is_android_app,
        },
    )


@login_required
@require_POST
def create_checkout(request):
    if settings.FREE_ACCESS:
        return redirect("dashboard:home" if request.user.is_authenticated else "home")
    if request.POST.get("platform") == "android":
        messages.info(
            request,
            _(
                "Subscriptions for the Android app are managed outside the app."
            ),
        )
        return redirect(reverse("subscriptions:plans") + "?platform=android")
    try:
        session = create_checkout_session(
            user=request.user,
            plan=request.POST.get("plan", ""),
            interval=request.POST.get("interval", ""),
            success_url=request.build_absolute_uri(
                reverse("subscriptions:plans") + "?payment=success"
            ),
            cancel_url=request.build_absolute_uri(
                reverse("subscriptions:plans") + "?payment=canceled"
            ),
        )
    except BillingError as exc:
        messages.error(request, str(exc))
        return redirect("subscriptions:plans")
    return redirect(session.url)


@login_required
@require_POST
def billing_portal(request):
    if settings.FREE_ACCESS:
        return redirect("dashboard:home" if request.user.is_authenticated else "home")
    if request.POST.get("platform") == "android":
        messages.info(
            request,
            _(
                "Subscriptions for the Android app are managed outside the app."
            ),
        )
        return redirect(reverse("subscriptions:plans") + "?platform=android")
    try:
        session = create_billing_portal_session(
            user=request.user,
            return_url=request.build_absolute_uri(
                reverse("subscriptions:plans")
            ),
        )
    except BillingError as exc:
        messages.error(request, str(exc))
        return redirect("subscriptions:plans")
    return redirect(session.url)


@csrf_exempt
@require_POST
def stripe_webhook(request):
    try:
        process_webhook(request.body, request.headers.get("Stripe-Signature", ""))
    except InvalidWebhook:
        return HttpResponse(_("Invalid webhook."), status=400)
    except BillingError:
        return HttpResponse(_("Billing service unavailable."), status=503)
    return HttpResponse(status=200)

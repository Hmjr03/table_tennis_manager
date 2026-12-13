from django.conf import settings


def subscription_access(request):
    if settings.FREE_ACCESS:
        return {"free_access": True, "account_subscription": None}
    if not request.user.is_authenticated:
        return {"account_subscription": None}
    try:
        subscription = request.user.subscription
    except AttributeError:
        subscription = None
    return {"account_subscription": subscription}

from django.conf import settings

REFRESH_COOKIE_NAME = 'refresh_token'
REFRESH_COOKIE_PATH = '/api/v1/auth/'


def get_client_ip(request):
    """IP réelle du client, y compris derrière un proxy/load balancer."""
    forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if forwarded_for:
        return forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


def set_refresh_cookie(response, refresh_token, max_age):
    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=str(refresh_token),
        httponly=True,
        # secure=True enverrait le cookie uniquement en HTTPS : désactivé tant
        # que DEBUG tourne sur http://localhost.
        secure=not settings.DEBUG,
        samesite='Strict',
        max_age=max_age,
        path=REFRESH_COOKIE_PATH,
    )


def refresh_max_age():
    return int(settings.SIMPLE_JWT['REFRESH_TOKEN_LIFETIME'].total_seconds())


def roles_payload(user):
    """Groupes Django exposés sous la forme que lit usePermission()."""
    return [{'ROLE_NOM': groupe.name} for groupe in user.groups.all()]

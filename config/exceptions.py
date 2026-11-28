import logging

from rest_framework.views import exception_handler

from authentification.utils import get_client_ip

logger = logging.getLogger('securite')


def _corps_erreur(data):
    """Le frontend lit error.response.data.message / .code pour ses toasts."""
    if isinstance(data, dict) and 'detail' in data:
        return {
            'message': data['detail'],
            'code': data.get('code', 'error'),
        }
    return {'message': 'Requête invalide.', 'code': 'invalid', 'errors': data}


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is None:
        return None

    if response.status_code in (401, 403):
        request = context.get('request') or getattr(context.get('view'), 'request', None)
        logger.warning(
            'Acces refuse %s depuis %s (user=%s, status=%s, detail=%s)',
            getattr(request, 'path', '?'),
            get_client_ip(request) if request else '?',
            getattr(getattr(request, 'user', None), 'id', None),
            response.status_code,
            response.data,
        )

    response.data = _corps_erreur(response.data)
    return response

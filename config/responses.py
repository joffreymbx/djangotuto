from rest_framework import status
from rest_framework.response import Response


def payload(data=None, message='', status_code=status.HTTP_200_OK):
    """Corps de succès attendu par le frontend : { data, message }."""
    return Response({'data': data, 'message': message}, status=status_code)


def erreur(message, status_code, code='error', **extra):
    """Corps d'erreur : le frontend lit error.response.data.message / .code."""
    return Response({'message': message, 'code': code, **extra}, status=status_code)

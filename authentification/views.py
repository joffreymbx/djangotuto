import logging

from django.contrib.auth import get_user_model
from django.core.exceptions import ObjectDoesNotExist
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.settings import api_settings
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from config.responses import erreur, payload

from .serializers import LoginSerializer, UtilisateurSerializer
from .utils import (
    REFRESH_COOKIE_NAME,
    REFRESH_COOKIE_PATH,
    get_client_ip,
    refresh_max_age,
    roles_payload,
    set_refresh_cookie,
)

User = get_user_model()

logger = logging.getLogger('securite')

# Les messages journalisés sont écrits sans accents : la console Windows (cp1252)
# les rendrait en caractères corrompus.


class LoginAPIView(APIView):
    """Retourne un access token ; le refresh token part uniquement en cookie HttpOnly."""

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'login'

    @extend_schema(summary='Connexion utilisateur', request=LoginSerializer)
    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={'request': request})
        if not serializer.is_valid():
            logger.warning(
                'Echec de connexion depuis %s (email=%s)',
                get_client_ip(request),
                request.data.get('email'),
            )
            return erreur(
                'Identifiants invalides.',
                status.HTTP_401_UNAUTHORIZED,
                code='invalid_credentials',
            )

        user = serializer.validated_data['user']
        refresh = RefreshToken.for_user(user)
        logger.info('Connexion reussie depuis %s (user_id=%s)', get_client_ip(request), user.id)

        response = payload(
            {
                'token': str(refresh.access_token),
                'user': UtilisateurSerializer(user).data,
                'roles': roles_payload(user),
            },
            message='Connexion réussie.',
        )
        set_refresh_cookie(response, refresh, max_age=refresh_max_age())
        return response


class RefreshAPIView(APIView):
    """Nouvel access token à partir du refresh token stocké en cookie HttpOnly."""

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'refresh'

    @extend_schema(summary='Rafraîchir l’access token')
    def post(self, request):
        token = request.COOKIES.get(REFRESH_COOKIE_NAME)
        if not token:
            return erreur(
                'Refresh token manquant.',
                status.HTTP_401_UNAUTHORIZED,
                code='token_not_valid',
            )

        try:
            # TokenRefreshSerializer seul effectue la rotation et la blacklist de
            # l'ancien token ; un RefreshToken(token).access_token laissé l'ancien
            # token réutilisable (rejeu).
            serializer = TokenRefreshSerializer(
                data={'refresh': token},
                context={'request': request},
            )
            serializer.is_valid(raise_exception=True)
        except (TokenError, InvalidToken, ObjectDoesNotExist):
            logger.warning('Refresh token invalide ou expire depuis %s', get_client_ip(request))
            response = erreur(
                'Session expirée, veuillez vous reconnecter.',
                status.HTTP_401_UNAUTHORIZED,
                code='session_expired',
            )
            response.delete_cookie(REFRESH_COOKIE_NAME, path=REFRESH_COOKIE_PATH)
            return response

        nouveau_refresh = serializer.validated_data.get('refresh')
        # L'identité revient du serveur à chaque renouvellement : le frontend
        # n'a pas à garder une copie faisant autorité de l'utilisateur ou de ses
        # groupes (ils peuvent avoir changé pendant la session).
        access = AccessToken(serializer.validated_data['access'])
        user = User.objects.get(pk=access.payload[api_settings.USER_ID_CLAIM])
        response = payload(
            {
                'token': serializer.validated_data['access'],
                'user': UtilisateurSerializer(user).data,
                'roles': roles_payload(user),
            },
            message='Token rafraîchi.',
        )
        if nouveau_refresh:
            set_refresh_cookie(response, nouveau_refresh, max_age=refresh_max_age())
        return response


class LogoutAPIView(APIView):
    """Blackliste le refresh token courant et supprime le cookie."""

    permission_classes = [IsAuthenticated]

    @extend_schema(summary='Déconnexion', request=None)
    def post(self, request):
        token = request.COOKIES.get(REFRESH_COOKIE_NAME)
        if token:
            try:
                RefreshToken(token).blacklist()
            except (TokenError, InvalidToken):
                # Token déjà invalide/expiré : ne bloque pas la déconnexion.
                pass

        logger.info('Deconnexion depuis %s (user_id=%s)', get_client_ip(request), request.user.id)
        response = payload(message='Déconnexion réussie.')
        response.delete_cookie(REFRESH_COOKIE_NAME, path=REFRESH_COOKIE_PATH)
        return response

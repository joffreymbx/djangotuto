from django.contrib.auth import authenticate, get_user_model
from rest_framework import serializers


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        User = get_user_model()
        user = User.objects.filter(email__iexact=attrs['email']).first()
        if user is None:
            # Message volontairement générique : ne jamais révéler si c'est
            # l'email ou le mot de passe qui est incorrect.
            raise serializers.ValidationError('Identifiants invalides.')

        # Passer par authenticate() et non user.check_password() : les signaux
        # Django (django-axes, AuditLogger...) doivent voir la tentative.
        authenticated = authenticate(
            request=self.context.get('request'),
            username=user.get_username(),
            password=attrs['password'],
        )
        if authenticated is None:
            raise serializers.ValidationError('Identifiants invalides.')
        if not authenticated.is_active:
            raise serializers.ValidationError('Ce compte est désactivé.')

        attrs['user'] = authenticated
        return attrs


class UtilisateurSerializer(serializers.ModelSerializer):
    """Clefs historiques lues par le frontend (Header.jsx, usePermission)."""

    USER_ID = serializers.IntegerField(source='id', read_only=True)
    NOM = serializers.CharField(source='last_name', read_only=True)
    PRENOM = serializers.CharField(source='first_name', read_only=True)
    EMAIL = serializers.EmailField(source='email', read_only=True)

    class Meta:
        model = get_user_model()
        fields = ('USER_ID', 'NOM', 'PRENOM', 'EMAIL')

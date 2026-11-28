from django.core.exceptions import ImproperlyConfigured
from rest_framework import permissions


class EstProprietaire(permissions.BasePermission):
    """Compare l'auteur de l'objet à l'utilisateur demandé (modèle avec un champ
    `cree_par`), car `IsAuthenticated` seul laisse un utilisateur lire les
    données d'un autre. À combiner avec un get_queryset() filtré."""

    def has_object_permission(self, request, view, obj):
        return obj.cree_par_id == request.user.id


class AccesRequis(permissions.BasePermission):
    """Autorise la vue seulement aux membres des groupes Django déclarés :

        class SuiviViewSet(viewsets.ReadOnlyModelViewSet):
            permission_classes = [IsAuthenticated, AccesRequis]
            groupes_requis = ('menu9',)

    Les menus React masqués ne protègent rien : c'est ici que l'accès se décide.
    """

    def has_permission(self, request, view):
        groupes_requis = getattr(view, 'groupes_requis', None)
        if not groupes_requis:
            raise ImproperlyConfigured(
                f'{view.__class__.__name__} doit définir groupes_requis pour utiliser AccesRequis.'
            )
        return request.user.is_authenticated and request.user.groups.filter(
            name__in=groupes_requis
        ).exists()

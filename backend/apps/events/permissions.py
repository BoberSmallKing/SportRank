from rest_framework import permissions


class IsEventOrganizer(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True

        return bool(
            request.user 
            and request.user.is_authenticated 
            and hasattr(request.user, 'organizer_profile')
        )

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True

        organizer_profile = getattr(request.user, 'organizer_profile', None)
        if not organizer_profile:
            return False

        if hasattr(obj, 'organizer'):
            return obj.organizer == organizer_profile

        if hasattr(obj, 'event'):
            return obj.event.organizer == organizer_profile

        return False
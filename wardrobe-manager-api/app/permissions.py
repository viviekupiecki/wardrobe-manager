from rest_framework.permissions import BasePermission, SAFE_METHODS


def is_admin_user(user):
    return user.is_authenticated and user.has_perm("app.is_admin")


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return is_admin_user(request.user)


class IsAdminOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.method in SAFE_METHODS or is_admin_user(request.user)
        )

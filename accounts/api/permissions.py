from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAuthenticatedAndActive(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.is_active)


class IsAdminUserRole(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.is_admin())


class RecordPermission(BasePermission):
    """
    VIEWER  — blocked from all record endpoints.
    ANALYST — read-only (GET, HEAD, OPTIONS).
    ADMIN   — full CRUD.
    """

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated and user.is_active):
            return False
        if user.is_viewer():
            return False
        if request.method in SAFE_METHODS:
            return user.is_analyst() or user.is_admin()
        return user.is_admin()

    def has_object_permission(self, request, view, obj):
        return self.has_permission(request, view)
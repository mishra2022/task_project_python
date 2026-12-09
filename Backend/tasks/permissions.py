from rest_framework.permissions import BasePermission

def is_admin(user):
    if not user.is_authenticated:
        return False
    if user.is_staff or user.is_superuser:
        return True
    return hasattr(user, "profile") and user.profile.role == "ADMIN"

class IsAdminUserRole(BasePermission):
    def has_permission(self, request, view):
        return is_admin(request.user)

class ProjectPermission(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated
    def has_object_permission(self, request, view, obj):
        return is_admin(request.user) or obj.tasks.filter(assigned_to=request.user).exists()

from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import generics, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status
from .models import UserProfile, Project, Task, TaskStatusHistory
from .serializers import RegisterSerializer, ProjectSerializer, TaskSerializer, UserSerializer
from .permissions import is_admin

User = get_user_model()

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

class UserListView(generics.ListAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    queryset = User.objects.all().select_related("profile").order_by("username")

class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated]
    queryset = Project.objects.all().select_related("created_by").prefetch_related("tasks")
    def get_queryset(self):
        qs = super().get_queryset()
        if is_admin(self.request.user):
            return qs
        return qs.filter(tasks__assigned_to=self.request.user).distinct()
    def perform_create(self, serializer):
        if not is_admin(self.request.user):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only Admins can create projects.")
        serializer.save(created_by=self.request.user)
    def update(self, request, *args, **kwargs):
        if not is_admin(request.user):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only Admins can update projects.")
        return super().update(request, *args, **kwargs)
    def destroy(self, request, *args, **kwargs):
        if not is_admin(request.user):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only Admins can delete projects.")
        return super().destroy(request, *args, **kwargs)

class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]
    queryset = Task.objects.all().select_related("project", "assigned_to", "created_by")
    def get_queryset(self):
        qs = super().get_queryset()
        if is_admin(self.request.user):
            return qs
        return qs.filter(assigned_to=self.request.user)
    def perform_create(self, serializer):
        if not is_admin(self.request.user):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only Admins can create and assign tasks.")
        serializer.save(created_by=self.request.user)
    def update(self, request, *args, **kwargs):
        task = self.get_object()
        if not is_admin(request.user):
            allowed = {"status"}
            if set(request.data.keys()) - allowed:
                from rest_framework.exceptions import PermissionDenied
                raise PermissionDenied("Users can update only the status of their assigned tasks.")
            if task.assigned_to_id != request.user.id:
                from rest_framework.exceptions import PermissionDenied
                raise PermissionDenied("You can update only your assigned tasks.")
        old_status = task.status
        response = super().update(request, *args, **kwargs)
        task.refresh_from_db()
        if old_status != task.status:
            TaskStatusHistory.objects.create(task=task, old_status=old_status,
                new_status=task.status, changed_by=request.user, note="Updated through API")
        return response
    def partial_update(self, request, *args, **kwargs):
        return self.update(request, *args, partial=True, **kwargs)
    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated], url_path="close-overdue")
    def close_overdue(self, request, pk=None):
        if not is_admin(request.user):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only Admins can close overdue tasks.")
        task = self.get_object()
        if task.status != "OVERDUE":
            return Response({"detail": "Only OVERDUE tasks can be closed."}, status=400)
        task.status = "CLOSED"
        task.save(update_fields=["status", "updated_at"])
        TaskStatusHistory.objects.create(task=task, old_status="OVERDUE", new_status="CLOSED",
                                         changed_by=request.user, note="Closed by Admin")
        return Response({"detail": "Overdue task closed.", "task": TaskSerializer(task).data})

from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import RegisterView, UserListView, ProjectViewSet, TaskViewSet

router = DefaultRouter()
router.register("projects", ProjectViewSet, basename="project")
router.register("tasks", TaskViewSet, basename="task")
urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("users/", UserListView.as_view(), name="users"),
    path("", include(router.urls)),
]

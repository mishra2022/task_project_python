from datetime import timedelta
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient
from .models import UserProfile, Project, Task

User = get_user_model()

class TaskRulesTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username="admin", password="AdminPass123!")
        UserProfile.objects.create(user=self.admin, role="ADMIN")
        self.user = User.objects.create_user(username="worker", password="WorkerPass123!")
        UserProfile.objects.create(user=self.user, role="USER")
        self.project = Project.objects.create(name="Demo", created_by=self.admin)
        self.task = Task.objects.create(project=self.project, title="Late task",
            due_date=timezone.now()-timedelta(days=1), assigned_to=self.user, created_by=self.admin)
    def test_overdue_command_marks_task(self):
        call_command("mark_overdue")
        self.task.refresh_from_db()
        self.assertEqual(self.task.status, "OVERDUE")
    def test_user_cannot_close_overdue(self):
        self.task.status = "OVERDUE"
        self.task.save()
        client = APIClient()
        client.force_authenticate(self.user)
        response = client.post(f"/api/tasks/{self.task.id}/close-overdue/")
        self.assertEqual(response.status_code, 403)

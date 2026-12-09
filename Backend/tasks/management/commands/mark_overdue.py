from django.core.management.base import BaseCommand
from django.utils import timezone
from tasks.models import Task, TaskStatusHistory

class Command(BaseCommand):
    help = "Mark tasks past their due date as OVERDUE unless DONE or already CLOSED."
    def handle(self, *args, **options):
        now = timezone.now()
        qs = Task.objects.filter(due_date__lt=now).exclude(status__in=["DONE", "CLOSED"]).exclude(status="OVERDUE")
        count = 0
        for task in qs.iterator():
            old = task.status
            task.status = "OVERDUE"
            task.save(update_fields=["status", "updated_at"])
            TaskStatusHistory.objects.create(task=task, old_status=old, new_status="OVERDUE",
                changed_by=None, note="Automatically marked overdue")
            count += 1
        self.stdout.write(self.style.SUCCESS(f"Marked {count} task(s) overdue."))

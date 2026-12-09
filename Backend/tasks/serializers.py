from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from .models import UserProfile, Project, Task

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    class Meta:
        model = User
        fields = ("id", "username", "email", "password", "role")
    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        UserProfile.objects.create(user=user, role="USER")
        return user

class UserSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()
    def get_role(self, obj):
        if obj.is_staff or obj.is_superuser:
            return "ADMIN"
        return getattr(getattr(obj, "profile", None), "role", "USER")
    class Meta:
        model = User
        fields = ("id", "username", "email", "role")

class ProjectSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    class Meta:
        model = Project
        fields = ("id", "name", "description", "created_by", "created_at")
        read_only_fields = ("id", "created_at")

class TaskSerializer(serializers.ModelSerializer):
    assigned_to_detail = UserSerializer(source="assigned_to", read_only=True)
    project_name = serializers.CharField(source="project.name", read_only=True)
    class Meta:
        model = Task
        fields = ("id", "project", "project_name", "title", "description", "status",
                  "priority", "due_date", "assigned_to", "assigned_to_detail", "created_by",
                  "created_at", "updated_at")
        read_only_fields = ("id", "created_by", "created_at", "updated_at")
    def validate(self, attrs):
        request = self.context.get("request")
        new_status = attrs.get("status")
        instance = self.instance
        if instance and instance.status == "OVERDUE" and new_status == "IN_PROGRESS":
            raise serializers.ValidationError({"status": "Overdue tasks cannot return to IN_PROGRESS."})
        if instance and new_status == "CLOSED":
            is_admin = request and request.user.is_authenticated and request.user.profile.role == "ADMIN"
            if instance.status != "OVERDUE" or not is_admin:
                raise serializers.ValidationError({"status": "Only Admins can close overdue tasks."})
        return attrs

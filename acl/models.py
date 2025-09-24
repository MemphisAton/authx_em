from django.conf import settings
from django.db import models

SCOPE_ANY = "any"
SCOPE_OWN = "own"
SCOPE_CHOICES = [(SCOPE_ANY, "any"), (SCOPE_OWN, "own")]


class Role(models.Model):
    id = models.BigAutoField(primary_key=True)
    code = models.CharField(max_length=50, unique=True)  # 'admin', 'manager', 'viewer'
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.code


class Permission(models.Model):
    id = models.BigAutoField(primary_key=True)
    resource = models.CharField(max_length=100)  # 'projects'
    action = models.CharField(max_length=50)  # 'read', 'create', 'update', 'delete'
    scope = models.CharField(max_length=10, choices=SCOPE_CHOICES, default=SCOPE_ANY)

    class Meta:
        unique_together = ("resource", "action", "scope")

    def __str__(self):
        return f"{self.resource}:{self.action}:{self.scope}"


class RolePermission(models.Model):
    id = models.BigAutoField(primary_key=True)
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="role_permissions")
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE, related_name="permission_roles")

    class Meta:
        unique_together = ("role", "permission")


class UserRole(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="user_roles")
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="role_users")

    class Meta:
        unique_together = ("user", "role")

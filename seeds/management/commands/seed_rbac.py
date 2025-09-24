from django.core.management.base import BaseCommand

from acl.models import Role, Permission, RolePermission, SCOPE_ANY, SCOPE_OWN


class Command(BaseCommand):
    help = "Create base RBAC roles and permissions"

    def handle(self, *args, **options):
        # Роли
        admin, _ = Role.objects.get_or_create(code="admin", defaults={"name": "Administrator"})
        manager, _ = Role.objects.get_or_create(code="manager", defaults={"name": "Manager"})
        viewer, _ = Role.objects.get_or_create(code="viewer", defaults={"name": "Viewer"})

        # Права для ресурса "projects"
        perms = []
        perms.append(Permission.objects.get_or_create(resource="projects", action="read", scope=SCOPE_ANY)[0])
        perms.append(Permission.objects.get_or_create(resource="projects", action="read", scope=SCOPE_OWN)[0])
        perms.append(Permission.objects.get_or_create(resource="projects", action="create", scope=SCOPE_ANY)[0])
        perms.append(Permission.objects.get_or_create(resource="projects", action="update", scope=SCOPE_OWN)[0])
        perms.append(Permission.objects.get_or_create(resource="projects", action="delete", scope=SCOPE_OWN)[0])

        # Admin — все
        RolePermission.objects.filter(role=admin).delete()
        RolePermission.objects.bulk_create([RolePermission(role=admin, permission=p) for p in perms])

        # Manager — read:any, create:any, update:own
        RolePermission.objects.filter(role=manager).delete()
        allowed_for_manager = [("projects", "read", SCOPE_ANY), ("projects", "create", SCOPE_ANY),
                               ("projects", "update", SCOPE_OWN)]
        mp = [p for p in perms if (p.resource, p.action, p.scope) in allowed_for_manager]
        RolePermission.objects.bulk_create([RolePermission(role=manager, permission=p) for p in mp])

        # Viewer — read:any
        RolePermission.objects.filter(role=viewer).delete()
        vp = [p for p in perms if (p.resource, p.action, p.scope) == ("projects", "read", SCOPE_ANY)]
        RolePermission.objects.bulk_create([RolePermission(role=viewer, permission=p) for p in vp])

        self.stdout.write(self.style.SUCCESS("RBAC seeded"))

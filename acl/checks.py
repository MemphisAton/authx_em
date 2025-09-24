from typing import Optional

from .models import Permission, RolePermission, UserRole, SCOPE_ANY, SCOPE_OWN


def user_has_permission(user_id: int, resource: str, action: str, owner_id: Optional[int] = None) -> bool:
    """
    Правило:
      - если есть разрешение (resource, action, any) через любую роль → OK
      - иначе, если есть (resource, action, own) и owner_id == user_id → OK
      - иначе → False
    """
    # Все роли пользователя
    role_ids = list(UserRole.objects.filter(user_id=user_id).values_list("role_id", flat=True))
    if not role_ids:
        return False

    # Какие permissions прикреплены к ролям
    perm_qs = RolePermission.objects.filter(role_id__in=role_ids).values_list("permission_id", flat=True)
    if not perm_qs.exists():
        return False

    # Ищем подходящие разрешения
    perms = Permission.objects.filter(id__in=perm_qs, resource=resource, action=action)
    if not perms.exists():
        return False

    # Есть ли 'any'?
    if perms.filter(scope=SCOPE_ANY).exists():
        return True

    # 'own' прокатывает только если передан owner_id и он совпадает с user_id
    if owner_id is not None and owner_id == user_id and perms.filter(scope=SCOPE_OWN).exists():
        return True

    return False

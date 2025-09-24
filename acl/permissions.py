from rest_framework.permissions import BasePermission
from rest_framework.request import Request

from .checks import user_has_permission


class HasPermission(BasePermission):
    """
    Использование:
      В вьюхе указать атрибуты:
        resource = "projects"
        action = "read" | "create" | "update" | "delete"
        get_owner_id(self, request, obj=None) -> Optional[int]  # опционально

      - На list/create используем has_permission (obj=None)
      - На retrieve/update/delete используем has_object_permission (obj известен)
    """

    def has_permission(self, request: Request, view) -> bool:
        resource = getattr(view, "resource", None)
        action = getattr(view, "action_name", None)  # не путать с view.action у ViewSet
        if not resource or not action:
            return True  # по умолчанию не блокируем, если не задано

        owner_id = None
        if hasattr(view, "get_owner_id"):
            owner_id = view.get_owner_id(request, obj=None)

        user = request.user
        if not user or not user.is_authenticated:
            return False

        return user_has_permission(user.id, resource, action, owner_id)

    def has_object_permission(self, request: Request, view, obj) -> bool:
        resource = getattr(view, "resource", None)
        action = getattr(view, "action_name", None)
        if not resource or not action:
            return True

        owner_id = None
        if hasattr(view, "get_owner_id"):
            owner_id = view.get_owner_id(request, obj=obj)

        user = request.user
        if not user or not user.is_authenticated:
            return False

        return user_has_permission(user.id, resource, action, owner_id)

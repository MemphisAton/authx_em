from django.urls import path
from .views import RolesView, PermissionsView, RolePermissionsAssignView, UserRolesAssignView

urlpatterns = [
    path("roles/", RolesView.as_view(), name="acl-roles"),
    path("permissions/", PermissionsView.as_view(), name="acl-permissions"),
    path("roles/<int:role_id>/permissions/", RolePermissionsAssignView.as_view(), name="acl-role-perms"),
    path("users/<int:user_id>/roles/", UserRolesAssignView.as_view(), name="acl-user-roles"),
]

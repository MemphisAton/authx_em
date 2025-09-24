from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Role, Permission, RolePermission, UserRole
from .serializers import RoleSerializer, PermissionSerializer


class AdminOnly(APIView):
    permission_classes = [IsAuthenticated]

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        if not request.user.is_superuser:
            self.permission_denied(request, message="Admin only")


class RolesView(AdminOnly):
    @swagger_auto_schema(responses={200: RoleSerializer(many=True)})
    def get(self, request):
        roles = Role.objects.all()
        return Response(RoleSerializer(roles, many=True).data)

    @swagger_auto_schema(
        request_body=RoleSerializer,
        responses={201: RoleSerializer}
    )
    def post(self, request):
        ser = RoleSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        role = ser.save()
        return Response(RoleSerializer(role).data, status=status.HTTP_201_CREATED)


class PermissionsView(AdminOnly):
    @swagger_auto_schema(responses={200: PermissionSerializer(many=True)})
    def get(self, request):
        perms = Permission.objects.all()
        return Response(PermissionSerializer(perms, many=True).data)

    @swagger_auto_schema(
        request_body=PermissionSerializer,
        responses={201: PermissionSerializer}
    )
    def post(self, request):
        ser = PermissionSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        perm = ser.save()
        return Response(PermissionSerializer(perm).data, status=status.HTTP_201_CREATED)


class RolePermissionsAssignView(AdminOnly):
    """
    PUT /api/acl/roles/{role_id}/permissions
    body: {"permission_ids": [1,2,3]}
    """

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                "permission_ids": openapi.Schema(
                    type=openapi.TYPE_ARRAY,
                    items=openapi.Items(type=openapi.TYPE_INTEGER),
                    description="IDs of permissions"
                )
            },
            required=["permission_ids"]
        ),
        responses={200: openapi.Response("Updated")}
    )
    def put(self, request, role_id: int):
        permission_ids = request.data.get("permission_ids", [])
        try:
            role = Role.objects.get(id=role_id)
        except Role.DoesNotExist:
            return Response({"detail": "Role not found"}, status=404)

        RolePermission.objects.filter(role=role).delete()
        bulk = [RolePermission(role=role, permission_id=pid) for pid in permission_ids]
        RolePermission.objects.bulk_create(bulk)
        return Response({"detail": "updated"})


class UserRolesAssignView(AdminOnly):
    """
    PUT /api/acl/users/{user_id}/roles
    body: {"role_ids": [1,2]}
    """

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                "role_ids": openapi.Schema(
                    type=openapi.TYPE_ARRAY,
                    items=openapi.Items(type=openapi.TYPE_INTEGER),
                    description="IDs of roles"
                )
            },
            required=["role_ids"]
        ),
        responses={200: openapi.Response("Updated")}
    )
    def put(self, request, user_id: int):
        role_ids = request.data.get("role_ids", [])
        UserRole.objects.filter(user_id=user_id).delete()
        bulk = [UserRole(user_id=user_id, role_id=r) for r in role_ids]
        UserRole.objects.bulk_create(bulk)
        return Response({"detail": "updated"})

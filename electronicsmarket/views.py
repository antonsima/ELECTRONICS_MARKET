from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from users.models import User

from .filters import NodeFilter, ProductFilter
from .models import Contact, Employee, Node, Product
from .permissions import IsActiveEmployee
from .serializers import (ContactSerializer, EmployeeSerializer,
                          NodeCreateSerializer, NodeSerializer,
                          ProductSerializer, UserSerializer)


class ContactViewSet(viewsets.ModelViewSet):
    queryset = Contact.objects.all()
    serializer_class = ContactSerializer
    permission_classes = [IsAuthenticated, IsActiveEmployee]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["country", "city"]


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated, IsActiveEmployee]
    filter_backends = [DjangoFilterBackend]
    filterset_class = ProductFilter

    @action(detail=False, methods=["get"])
    def recent(self, request):
        """Дополнительный эндпоинт для получения недавних продуктов"""
        recent_products = Product.objects.order_by("-release_date")[:10]
        serializer = self.get_serializer(recent_products, many=True)
        return Response(serializer.data)


class NodeViewSet(viewsets.ModelViewSet):
    queryset = (
        Node.objects.all()
        .select_related("contact", "supplier")
        .prefetch_related("products")
    )
    permission_classes = [IsAuthenticated, IsActiveEmployee]
    filter_backends = [DjangoFilterBackend]
    filterset_class = NodeFilter

    def get_serializer_class(self):
        if self.action == "create":
            return NodeCreateSerializer
        return NodeSerializer

    def perform_create(self, serializer):
        """Создание узла с валидацией"""
        instance = serializer.save()
        # Дополнительная валидация после сохранения
        instance.full_clean()

    @action(detail=False, methods=["get"])
    def hierarchy(self, request):
        """Эндпоинт для получения полной иерархии сети"""
        roots = Node.objects.filter(supplier=None)
        hierarchy_data = []

        for root in roots:
            hierarchy_data.append(self.build_hierarchy(root))

        return Response(hierarchy_data)

    def build_hierarchy(self, node):
        """Рекурсивное построение иерархии"""
        children = Node.objects.filter(supplier=node)
        serializer = self.get_serializer(node)
        data = serializer.data

        if children:
            data["children"] = [self.build_hierarchy(child) for child in children]

        return data

    @action(detail=False, methods=["get"])
    def with_debt(self, request):
        """Эндпоинт для узлов с задолженностью"""
        nodes_with_debt = Node.objects.filter(debt_to_supplier__gt=0)
        page = self.paginate_queryset(nodes_with_debt)

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(nodes_with_debt, many=True)
        return Response(serializer.data)


class EmployeeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Employee.objects.all().select_related("user")
    serializer_class = EmployeeSerializer
    permission_classes = [IsAuthenticated, IsActiveEmployee]

    def get_queryset(self):
        # Сотрудники видят только активных коллег
        return Employee.objects.filter(is_active=True)


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all().select_related("employee")
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsActiveEmployee]

    @action(detail=False, methods=["get"])
    def me(self, request):
        """Эндпоинт для получения информации о текущем пользователе"""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)

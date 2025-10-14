from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from .models import Contact, Employee, Node, Product


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ["email", "country", "city", "street", "house_number"]
    list_filter = ["country", "city"]
    search_fields = ["email", "country", "city"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "model", "release_date"]
    list_filter = ["release_date"]
    search_fields = ["name", "model"]


@admin.register(Node)
class NodeAdmin(admin.ModelAdmin):
    list_display = [
        "name",
        "node_type",
        "hierarchy_level",
        "supplier_link",
        "debt_to_supplier",
        "created_at",
    ]
    list_filter = ["node_type", "contact__city", "created_at"]
    search_fields = ["name", "contact__city", "contact__country"]
    actions = ["clear_debt"]

    def supplier_link(self, obj):
        if obj.supplier:
            url = reverse("admin:electronicsmarket_node_change", args=[obj.supplier.id])
            return format_html('<a href="{}">{}</a>', url, obj.supplier.name)
        return "Нет поставщика"

    supplier_link.short_description = "Поставщик"

    def hierarchy_level(self, obj):
        return obj.hierarchy_level

    hierarchy_level.short_description = "Уровень иерархии"

    @admin.action(description="Очистить задолженность выбранных объектов")
    def clear_debt(self, request, queryset):
        updated = queryset.update(debt_to_supplier=0.00)
        self.message_user(request, f"Задолженность очищена для {updated} объектов")


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ["user", "is_active", "position", "department", "created_at"]
    list_filter = ["is_active", "department", "created_at"]
    search_fields = [
        "user__username",
        "user__first_name",
        "user__last_name",
        "position",
    ]
    actions = ["activate_employees", "deactivate_employees"]

    @admin.action(description="Активировать выбранных сотрудников")
    def activate_employees(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f"Активировано {updated} сотрудников")

    @admin.action(description="Деактивировать выбранных сотрудников")
    def deactivate_employees(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f"Деактивировано {updated} сотрудников")

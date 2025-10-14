from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

# Создаем router для API
router = DefaultRouter()
router.register(r"contacts", views.ContactViewSet, basename="contact")
router.register(r"products", views.ProductViewSet, basename="product")
router.register(r"nodes", views.NodeViewSet, basename="node")
router.register(r"employees", views.EmployeeViewSet, basename="employee")
router.register(r"users", views.UserViewSet, basename="user")

urlpatterns = [
    path("api/", include(router.urls)),
    path("api/auth/", include("rest_framework.urls")),  # Для авторизации через сессии
]

# Дополнительные URL для специальных эндпоинтов
extra_urlpatterns = [
    path(
        "api/nodes/hierarchy/",
        views.NodeViewSet.as_view({"get": "hierarchy"}),
        name="nodes-hierarchy",
    ),
    path("api/users/me/", views.UserViewSet.as_view({"get": "me"}), name="user-me"),
]

urlpatterns += extra_urlpatterns

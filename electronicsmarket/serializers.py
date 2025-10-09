from rest_framework import serializers
from .models import Contact, Product, Node, Employee
from django.contrib.auth.models import User


class ContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contact
        fields = '__all__'


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'


class NodeSerializer(serializers.ModelSerializer):
    contact = ContactSerializer()
    products = ProductSerializer(many=True, read_only=True)
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    hierarchy_level = serializers.ReadOnlyField()

    class Meta:
        model = Node
        fields = [
            'id', 'name', 'node_type', 'contact', 'products',
            'supplier', 'supplier_name', 'debt_to_supplier',
            'created_at', 'hierarchy_level'
        ]
        read_only_fields = ['debt_to_supplier', 'created_at', 'hierarchy_level']


class NodeCreateSerializer(serializers.ModelSerializer):
    contact = ContactSerializer()

    class Meta:
        model = Node
        fields = [
            'id', 'name', 'node_type', 'contact', 'products',
            'supplier', 'debt_to_supplier'
        ]

    def create(self, validated_data):
        contact_data = validated_data.pop('contact')
        products_data = validated_data.pop('products', [])

        # Создаем контакт
        contact = Contact.objects.create(**contact_data)

        # Создаем узел сети
        node = Node.objects.create(contact=contact, **validated_data)

        # Добавляем продукты
        if products_data:
            node.products.set(products_data)

        return node


class EmployeeSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    first_name = serializers.CharField(source='user.first_name', read_only=True)
    last_name = serializers.CharField(source='user.last_name', read_only=True)

    class Meta:
        model = Employee
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'is_active', 'position', 'department', 'created_at'
        ]
        read_only_fields = ['created_at']


class UserSerializer(serializers.ModelSerializer):
    employee = EmployeeSerializer(read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'employee']
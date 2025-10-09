from django.core.exceptions import ValidationError
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

from users.models import User


class Contact(models.Model):
    """Модель контактной информации для звеньев сети"""
    email = models.EmailField(
        verbose_name='Email',
        max_length=255
    )
    country = models.CharField(
        verbose_name='Страна',
        max_length=100
    )
    city = models.CharField(
        verbose_name='Город',
        max_length=100
    )
    street = models.CharField(
        verbose_name='Улица',
        max_length=255
    )
    house_number = models.CharField(
        verbose_name='Номер дома',
        max_length=10
    )

    class Meta:
        verbose_name = 'Контакт'
        verbose_name_plural = 'Контакты'

    def __str__(self):
        return f'{self.country}, {self.city}, {self.street}, {self.house_number}'


class Product(models.Model):
    """Модель продукта электроники"""
    name = models.CharField(
        verbose_name='Название продукта',
        max_length=255
    )
    model = models.CharField(
        verbose_name='Модель',
        max_length=255
    )
    release_date = models.DateField(
        verbose_name='Дата выхода на рынок'
    )

    class Meta:
        verbose_name = 'Продукт'
        verbose_name_plural = 'Продукты'
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.model})'


class Node(models.Model):
    """Модель звена торговой сети (Завод, Розничная сеть, ИП)"""

    class NodeType(models.TextChoices):
        FACTORY = 'factory', 'Завод'
        RETAIL_NETWORK = 'retail', 'Розничная сеть'
        INDIVIDUAL_ENTREPRENEUR = 'entrepreneur', 'Индивидуальный предприниматель'

    name = models.CharField(
        verbose_name='Название',
        max_length=255,
        unique=True
    )
    node_type = models.CharField(
        verbose_name='Тип звена',
        max_length=20,
        choices=NodeType.choices
    )
    contact = models.OneToOneField(
        Contact,
        verbose_name='Контактная информация',
        on_delete=models.CASCADE,
        related_name='node'
    )
    products = models.ManyToManyField(
        Product,
        verbose_name='Продукты',
        related_name='nodes',
        blank=True
    )
    supplier = models.ForeignKey(
        'self',
        verbose_name='Поставщик',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='children'
    )
    debt_to_supplier = models.DecimalField(
        verbose_name='Задолженность перед поставщиком',
        max_digits=15,
        decimal_places=2,
        default=0.00
    )
    created_at = models.DateTimeField(
        verbose_name='Время создания',
        auto_now_add=True
    )

    class Meta:
        verbose_name = 'Звено сети'
        verbose_name_plural = 'Звенья сети'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.get_node_type_display()}: {self.name}'

    @property
    def hierarchy_level(self):
        """Автоматический расчет уровня иерархии"""
        if self.supplier is None:
            return 0  # Завод
        return self.supplier.hierarchy_level + 1

    def clean(self):
        """Валидация данных перед сохранением"""
        # Завод не может иметь поставщика
        if self.node_type == self.NodeType.FACTORY and self.supplier:
            raise ValidationError('Завод не может иметь поставщика')

        # Проверка на циклические связи
        if self.supplier and self.supplier.id == self.id:
            raise ValidationError('Объект не может быть своим собственным поставщиком')

        # Проверка максимальной глубины иерархии
        if self.hierarchy_level > 2:
            raise ValidationError('Максимальная глубина иерархии - 3 уровня')

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)


class Employee(models.Model):
    """Модель сотрудника для управления доступом к API"""
    user = models.OneToOneField(
        User,
        verbose_name='Пользователь системы',
        on_delete=models.CASCADE,
        related_name='employee'
    )
    is_active = models.BooleanField(
        verbose_name='Активный сотрудник',
        default=True
    )
    position = models.CharField(
        verbose_name='Должность',
        max_length=100,
        blank=True
    )
    department = models.CharField(
        verbose_name='Отдел',
        max_length=100,
        blank=True
    )
    created_at = models.DateTimeField(
        verbose_name='Дата создания',
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        verbose_name='Дата обновления',
        auto_now=True
    )

    class Meta:
        verbose_name = 'Сотрудник'
        verbose_name_plural = 'Сотрудники'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.get_full_name()} ({self.user.username})'

    @property
    def is_active_employee(self):
        """Проверка, является ли сотрудник активным"""
        return self.is_active and self.user.is_active


# Сигналы для автоматического создания профиля сотрудника при создании пользователя
@receiver(post_save, sender=User)
def create_employee_profile(sender, instance, created, **kwargs):
    if created:
        Employee.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_employee_profile(sender, instance, **kwargs):
    if hasattr(instance, 'employee'):
        instance.employee.save()
from django_filters import rest_framework as filters

from .models import Node, Product


class NodeFilter(filters.FilterSet):
    country = filters.CharFilter(field_name="contact__country", lookup_expr="iexact")
    city = filters.CharFilter(field_name="contact__city", lookup_expr="iexact")
    node_type = filters.ChoiceFilter(choices=Node.NodeType.choices)
    has_debt = filters.BooleanFilter(
        field_name="debt_to_supplier", method="filter_has_debt"
    )

    class Meta:
        model = Node
        fields = ["country", "city", "node_type", "supplier"]

    def filter_has_debt(self, queryset, name, value):
        if value:
            return queryset.filter(debt_to_supplier__gt=0)
        return queryset.filter(debt_to_supplier=0)


class ProductFilter(filters.FilterSet):
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")
    model = filters.CharFilter(field_name="model", lookup_expr="icontains")
    release_year = filters.NumberFilter(field_name="release_date", lookup_expr="year")

    class Meta:
        model = Product
        fields = ["name", "model", "release_year"]

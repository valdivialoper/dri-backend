from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins
from rest_framework.filters import SearchFilter, OrderingFilter


class UserListMixin(mixins.ListModelMixin):
    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]
    search_fields = ["email"]
    filterset_fields = {
        "id": ["exact", "in"],
        "person__person_id": ["exact", "in"],
    }
    ordering_fields = "__all__"
    ordering = ["-created_at"]

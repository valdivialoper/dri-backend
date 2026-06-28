from django.db.models import Q
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.business.persons.models import Person


class PersonSearchMixin(object):
    def __get_data(self, count=3):
        persons_admin = Person.objects.filter(user__is_admin=True).values_list(
            "id", flat=True
        )
        base_queryset = Person.objects.filter(~Q(id__in=persons_admin)).order_by(
            "name", "last_name"
        )

        ci = self.request.query_params.get("ci")
        email = self.request.query_params.get("email")

        if ci:
            return base_queryset.filter(identity_card__startswith=ci)[:count]
        if email:
            return base_queryset.filter(email__startswith=email)[:count]

        return base_queryset[:count]

    @action(methods=["GET"], detail=False, url_path="search", url_name="search")
    def search(self, request, *args, **kwargs):
        count = int(request.query_params.get("count", 3))
        data = self.__get_data(count=count)
        serializer = self.get_serializer(data, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

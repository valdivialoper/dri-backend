import typing
from copy import copy
from enum import Enum
from functools import lru_cache
from typing import Any
from urllib import parse

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.db.models import Q as DQ
from django.urls import Resolver404, get_script_prefix, resolve
from django.utils.encoding import uri_to_iri, force_str
from django.utils.translation import gettext_lazy as _
from drf_spectacular.utils import OpenApiParameter
from elasticsearch_dsl import Document, Q
from rest_framework.exceptions import ValidationError
from rest_framework.filters import BaseFilterBackend, SearchFilter


class UrlFilter(BaseFilterBackend):
    """
    Filtro para obtener los objetos a partir un url o lista de urls separados por coma.
    """

    url_param = "urls"
    url_title = _("URLs")
    url_description = _("URL list to filter by")

    # noinspection PyMethodMayBeStatic
    def get_view_name(self, view):
        return getattr(view, "url_view_name", f"{view.basename}-detail")

    # noinspection PyMethodMayBeStatic
    def get_lookup_field(self, view):
        return getattr(view, "lookup_field", "pk")

    def get_urls(self, request):
        urls_as_string: str | None = request.query_params.get(self.url_param, None)
        if urls_as_string is None:
            return None

        urls = urls_as_string.split(",")
        return urls

    # noinspection PyMethodMayBeStatic
    def parse_url(self, url):

        try:
            http_prefix = url.startswith(("http:", "https:"))
        except AttributeError:
            raise ValidationError({f"{url}": "Invalid URL"})

        if http_prefix:
            # If needed convert absolute URLs to relative path
            url = parse.urlparse(url).path
            prefix = get_script_prefix()
            if url.startswith(prefix):
                url = "/" + url[len(prefix) :]

        url = uri_to_iri(parse.unquote(url))

        return url

    def get_match_kwargs(self, url, view, request):
        url = self.parse_url(url)

        try:
            match = resolve(url)
        except Resolver404:
            raise ValidationError({f"{url}": "Invalid hyperlink - No URL match."})

        view_name = self.get_view_name(view)

        try:
            expected_viewname = request.versioning_scheme.get_versioned_viewname(
                view_name, request
            )
        except AttributeError:
            expected_viewname = view_name

        if match.view_name != expected_viewname:
            raise ValidationError(
                {f"{url}": "Invalid hyperlink - Incorrect URL match."}
            )

        return match.kwargs

    def get_lookup_values(self, urls, request, queryset, view):
        parsed_urls = list(map(self.parse_url, urls))

        match_kwargs = list(
            map(lambda u: self.get_match_kwargs(u, view, request), parsed_urls)
        )
        lookup_field = self.get_lookup_field(view)
        lookup_values = [match[lookup_field] for match in match_kwargs]
        return lookup_values

    def filter_objects_by_urls(self, urls, request, queryset, view):
        """
        Return the object corresponding to a matched URL.

        Takes the matched URL conf arguments, and should return an
        object instance, or raise an `ObjectDoesNotExist` exception.
        """

        lookup_values = self.get_lookup_values(urls, request, queryset, view)
        lookup_field = self.get_lookup_field(view)
        lookup_kwarg = {f"{lookup_field}__in": lookup_values}
        return queryset.filter(**lookup_kwarg)

    def filter_queryset(self, request, queryset, view):
        urls = self.get_urls(request)

        if not urls:
            return queryset

        return self.filter_objects_by_urls(urls, request, queryset, view)

    def get_schema_fields(self, view):
        return OpenApiParameter(
            name=self.url_param,
            description=self.url_description,
        )

    def get_schema_operation_parameters(self, view):
        return [
            {
                "name": self.url_param,
                "required": False,
                "in": "query",
                "description": force_str(self.url_description),
                "schema": {
                    "type": "string",
                },
            },
        ]


class LookUpBasedSearchFilter(SearchFilter):
    class LookUps(Enum):
        MATCH = "match"
        MATCH_PHRASE = "match_phrase"
        MULTI_MATCH = "multi_match"
        PREFIX = "prefix"
        SUFFIX = "suffix"
        WILDCARD = "wildcard"

    look_ups: typing.Dict[LookUps, typing.Iterable[str]]
    document_class: Document = None

    def get_look_ups(self):
        return copy(self.look_ups)

    def get_document_class(self):
        try:
            return self.document_class
        except AttributeError:
            raise ImproperlyConfigured(
                f"Missing document class for {self.__class__.__name__}"
            )

    def get_q(self, look_up: "LookUpBasedSearchFilter.LookUps", **kwargs):
        """
        How queries should be formed.

        :param queries: an iterable of queries.
        :return: a joined criteria.
        """
        raise NotImplementedError()

    def generate_search_query(self, search_term) -> typing.Any:
        queries = []
        for key, value in self.get_look_ups().items():
            for field in value:
                queries.append(self.get_q(key, **{field: search_term}))

        return self.join_queries(queries)

    def join_queries(self, queries: typing.Iterable[Any]) -> typing.Any:
        """
        How queries should be joined.

        :param queries: an iterable of queries.
        :return: a joined criteria.
        """
        raise NotImplementedError()

    def filter_queryset(self, request, queryset, view):
        raise NotImplementedError()


class PostgresSearchFilter(LookUpBasedSearchFilter):
    """
    Custom search filter for Django ORM based queries.
    """

    def get_q(self, look_up, **kwargs):
        base = DQ()
        for k, v in kwargs.items():
            # noinspection SpellCheckingInspection
            base = base | DQ(**{f"{k}__icontains": v})
        return base

    def join_queries(self, queries: typing.Iterable[Any]) -> typing.Any:
        query = None

        for q in queries:
            if query:
                query = query | q
            else:
                query = q

        return query

    def filter_queryset(self, request, queryset, view):
        search = request.query_params.get(self.search_param, None)
        if not search:
            return queryset

        query = self.generate_search_query(search)
        queryset = queryset.filter(query)

        return queryset


class ElasticSearchFilter(LookUpBasedSearchFilter):
    """
    Custom search filter to support elasticsearch queries.
    """

    def get_q(self, look_up: LookUpBasedSearchFilter.LookUps, **kwargs):
        if look_up.value == self.LookUps.MULTI_MATCH.value:
            field = list(kwargs.keys())[0]
            query = kwargs[field]
            return Q(look_up.value, query=query, fields=[field])
        return Q(look_up.value, **kwargs)

    def join_queries(self, queries: typing.Iterable[Any]) -> typing.Any:
        return Q("bool", should=queries)

    def filter_queryset(self, request, queryset, view):
        search = request.query_params.get(self.search_param, None)
        if not search:
            return queryset

        ids = list(map(str, queryset.values_list("id", flat=True)))
        ids_filter = Q("terms", _id=ids)
        query = self.generate_search_query(search)
        search = self.get_document_class().search().query(query & ids_filter)
        queryset = search.to_queryset()

        return queryset


class CustomSearchFilter(LookUpBasedSearchFilter):
    strategy: typing.Dict[
        typing.Callable[..., bool], typing.Type[LookUpBasedSearchFilter]
    ] = {
        lambda: getattr(settings, "ELASTICSEARCH_DSL", None): ElasticSearchFilter,
    }

    fallback: LookUpBasedSearchFilter = PostgresSearchFilter()

    @lru_cache
    def get_strategy_class(self, strategy_class: typing.Type[LookUpBasedSearchFilter]):
        outer_lu = self.get_look_ups()
        outer_doc = self.get_document_class()

        class StrategySearchFilter(strategy_class):

            def get_document_class(self):
                return outer_doc

            def get_look_ups(self):
                return outer_lu

        return StrategySearchFilter()

    def get_strategy(self):
        return copy(self.strategy)

    def filter_queryset(self, request, queryset, view):
        for predicate, strategy_class in self.strategy.items():
            if predicate():
                return self.get_strategy_class(strategy_class).filter_queryset(
                    request, queryset, view
                )

        fallback_instance = self.get_strategy_class(type(self.fallback))
        return fallback_instance.filter_queryset(request, queryset, view)

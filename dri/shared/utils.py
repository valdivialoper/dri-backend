# data/utils.py
import logging
import os
from datetime import date
from decimal import Decimal
from html.parser import HTMLParser
from io import StringIO
from pathlib import Path
from typing import Type
from urllib import parse
from urllib.parse import urlencode, urlparse, urlunparse

from dauto.utils import singleton
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.db.models import Model
from django.urls import get_script_prefix, Resolver404, resolve
from django.utils.encoding import uri_to_iri
from django_restql.parser import Query
from dotenv import load_dotenv
from rest_framework.exceptions import ValidationError
from rest_framework.reverse import reverse

BASE_DIR = Path(__file__).resolve().parent


def read_dotenv(filename: str):
    """
    Read a dot env file in root dir

    :arg filename: Name of the file
    """
    dotenv_path = BASE_DIR.parent.parent.joinpath(filename)
    load_dotenv(dotenv_path=dotenv_path)


def strip_tags(html_text: str) -> str:
    """
    Elimina las etiquetas HTML de un texto y devuelve solo el contenido.

    Args:
        html_text (str): Texto con etiquetas HTML

    Returns:
        str: Texto sin etiquetas HTML
    """

    class MLStripper(HTMLParser):
        def __init__(self):
            super().__init__()
            self.reset()
            self.strict = False
            self.convert_charrefs = True
            self.text = StringIO()

        def handle_data(self, d):
            self.text.write(d)

        def get_data(self):
            return self.text.getvalue()

    stripper = MLStripper()
    stripper.feed(html_text)
    return stripper.get_data()


def get_env_variable(var_name):
    """Get the environment variable or return exception."""
    try:
        return os.environ[var_name]
    except KeyError:
        error_msg = "Set the {} environment variable".format(var_name)
        raise ImproperlyConfigured(error_msg)


def truncate_to_x_decimals(number, decimal_places: int = 2):
    """
    Truncate a number to a specified number of decimal places.

    :param number: The number to be truncated
    :param decimal_places: The number of decimal places to keep (default is 2)
    :return: The truncated number
    """

    # Convertir el número a cadena
    str_number = str(number)
    # Buscar la posición del punto decimal
    decimal_pos = str_number.find(".")

    if decimal_pos == -1:
        # Si no hay punto decimal, devolver el número tal cual
        return number

    # Tomar la parte de la cadena hasta dos lugares después del punto decimal
    truncated_str_number = str_number[: decimal_pos + decimal_places + 1]

    # Convertir de nuevo a float y retornar
    return float(truncated_str_number)


def reverse_querystring(
    view_name,
    request=None,
    urlconf=None,
    query_kwargs=None,
    kwargs=None,
):
    """
    Generate a URL with a query string.

    :param view_name: The name of the view
    :param request: The request object (optional)
    :param urlconf: The URL configuration (optional)
    :param query_kwargs: Dictionary of query parameters (optional)
    :param kwargs: Dictionary of view arguments (optional)
    :return: The generated URL with query string
    """

    base_url = reverse(view_name, request=request, urlconf=urlconf, kwargs=kwargs)
    if query_kwargs:
        return "{}?{}".format(base_url, urlencode(query_kwargs))
    return base_url


logger = logging.getLogger(__name__)


def replace_base_url(original_url: str) -> str:
    try:
        # Step 1: Parse the original URL
        parsed_url = urlparse(original_url)

        # Log the original URL and parsed components
        logger.debug(f"Original URL: {original_url}")
        logger.debug(f"Parsed URL: {parsed_url}")

        # Step 2: Parse the API base URL from settings
        api_base_url = urlparse(settings.API_BASE_URL)

        # Log the base URL and parsed components
        logger.debug(f"API Base URL: {settings.API_BASE_URL}")
        logger.debug(f"Parsed API Base URL: {api_base_url}")

        # Step 3: Replace the scheme and netloc
        new_scheme = api_base_url.scheme
        new_netloc = api_base_url.netloc

        # Log the new scheme and netloc
        logger.debug(f"New Scheme: {new_scheme}, New Netloc: {new_netloc}")

        # Reconstruct the new URL with the new base
        new_url = urlunparse((new_scheme, new_netloc) + parsed_url[2:])

        # Log the final new URL
        logger.debug(f"New URL: {new_url}")

        return str(new_url)
    except Exception as e:
        # Log any exceptions that occur
        logger.error(f"Error replacing base URL: {e}")
        raise


class ObjectResolverByUrl:
    """
    Class aimed at obtaining a resource by its URL.
    """

    lookup_field = "pk"

    def __init__(
        self,
        url: str,
        view_name: str,
        request,
        queryset,
        lookup_field: str | None = None,
    ):
        """
        Initialize the ObjectResolverByUrl.

        :param view_name: The name of the view
        :param request: The request object
        :param queryset: The queryset to search in
        :param lookup_field: The field to use for lookup (optional)
        """
        self.view_name = view_name

        if lookup_field:
            self.lookup_field = lookup_field

        self.request = request
        self.queryset = queryset
        self.url = self._parse_url(url)

    def _parse_url(self, url):
        """
        Parse the given URL and convert it to a relative path if necessary.

        :param url: The URL to parse
        :return: The parsed URL
        :raises ValidationError: If the URL is invalid
        """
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

    def _get_lookup_kwargs(self, url):
        """
        Get the lookup keyword arguments from the given URL.

        :param url: The URL to resolve
        :return: The lookup keyword arguments
        :raises ValidationError: If the URL is invalid or does not match the expected view name
        """
        url = self._parse_url(url)

        try:
            match = resolve(url)
        except Resolver404:
            raise ValidationError({f"{url}": "Invalid hyperlink - No URL match."})

        try:
            expected_viewname = self.request.versioning_scheme.get_versioned_viewname(
                self.view_name, self.request
            )
        except AttributeError:
            expected_viewname = self.view_name

        if match.view_name != expected_viewname:
            raise ValidationError(
                {f"{url}": "Invalid hyperlink - Incorrect URL match."}
            )

        return match.kwargs

    def __call__(self) -> Model | None:
        """
        Get the resource given its URL, returns None if it does not exist.

        :param url: The URL of the resource
        :return: The resource or None if it does not exist
        """
        lookup_kwarg = self._get_lookup_kwargs(self.url)
        return self.queryset.filter(**lookup_kwarg).first()


def list_to_comma_separated_str(a_list: list) -> str:
    """
    Convert a list of items to a comma-separated string.

    :param a_list: List of items to be converted.
    :return: Comma-separated string of the list items.
    """
    return ",".join(map(str, a_list))


@singleton
class DjangoRestqlUtils:
    """
    Util class for django-restql packages extended utilities like obtaining raw query from a parsed_query an others
    """

    # noinspection PyMethodMayBeStatic
    def remove_field_name(self, parsed_query: Query) -> Query:
        """
        Removes the field name from a parsed_query instance. Util when need to pass queries through services methods

        :param parsed_query: a parsed_query instance
        :return: a parsed_query with no field name
        """
        return Query(
            field_name=None,
            included_fields=parsed_query.included_fields,
            excluded_fields=parsed_query.excluded_fields,
            aliases=parsed_query.aliases,
            arguments=parsed_query.arguments,
        )

    # noinspection PyMethodMayBeStatic
    def has_fields(self, query: Query) -> bool:
        return (
            query.included_fields
            and "*" not in query.included_fields
            or query.excluded_fields
            or query.aliases
        )

    def _generate_raw_query(self, query_obj):
        def process_field(field):
            # Process each field: it may be a string (included/excluded field) or a nested Query object
            if isinstance(field, Query):
                # If it's a Query object, recursively call `generate_raw_query` on it
                nested_query = self.generate_raw_query(field)
                raw = f"{field.field_name}{{{nested_query}}}"
                raw = raw.replace("{{", "{")
                raw = raw.replace("}}", "}")
                return raw
            return field  # Otherwise, return the field directly

        result = []

        # Process included fields (with potential nesting)
        for field in query_obj.included_fields:
            result.append(process_field(field))

        # Process excluded fields (prefixed with '-')
        for field in query_obj.excluded_fields:
            result.append(f"-{field}")

        # Process aliases
        for field_name, alias in query_obj.aliases.items():
            result.remove(f"{field_name}")
            result.append(f"{alias}:{field_name}")

        # Combine all parts into a single comma-separated string

        return ",".join(result)

    def generate_raw_query(self, parsed_query: Query) -> str:
        """
        Utility for generate a raw query given a parsed_query

        E.g:
        Given:\n
        Q(field_name=None, included_fields=["id", "name", "age"], excluded_fields=[], aliases=[], arguments=[])

        Then
        raw = '{id,name,age}'

        :param parsed_query:
        :return:
        """

        return f"{{{self._generate_raw_query(parsed_query)}}}"


def calculate_months_difference(start_date, end_date):
    # Ensure the dates are in date format
    if isinstance(start_date, str):
        start_date = date.fromisoformat(start_date)
    if isinstance(end_date, str):
        end_date = date.fromisoformat(end_date)

    # Calculate the difference in years and months
    years_diff = end_date.year - start_date.year
    months_diff = end_date.month - start_date.month

    # Total months difference
    total_months = years_diff * 12 + months_diff

    return total_months


class ModelViewNameMapper:
    """
    Class for mapping model type to list and detail view names.
    """

    model_view_map: dict[type[Model], tuple[str, str]] = {}

    def _get_model_view_map(self) -> dict[type[Model], tuple[str, str]]:
        try:
            return self.model_view_map
        except AttributeError:
            raise ImproperlyConfigured(
                f"Missing model view map in {self.__class__.__name__}"
            )

    def _get_views_by_model(self, model: Type[Model] | Model) -> tuple[str, str]:
        """
        Return the given view_name for detail by a given model

        :param model: django model
        :return: view name
        """
        if isinstance(model, Model):
            model = type(model)

        views = self._get_model_view_map().get(model, None)

        if views:
            return views

        views = f"{model._meta.model_name}-detail", f"{model._meta.model_name}-list"

        return views

    def get_detail_view_name_by_model(self, model: Type[Model] | Model) -> str:
        """
        Return the detail view_name for a given model

        :param model: django model or django type model
        :return: view name
        """
        detail_view, _ = self._get_views_by_model(model)
        return detail_view

    def get_list_view_name_by_model(self, model: Type[Model] | Model) -> str:
        """
        Return the list view_name for a given model

        :param model: django model or django type model
        :return: view name
        """
        _, list_view = self._get_views_by_model(model)
        return list_view


def format_number_with_commas(num: float | None) -> str:
    if num is None or not isinstance(num, (int, float, Decimal)):
        return ""

    return f"{num:,.2f}"

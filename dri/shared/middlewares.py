# redirect_middleware.py
from django.urls import resolve, Resolver404
from django.utils.deprecation import MiddlewareMixin


class RedirectV1ToApiV1Middleware(MiddlewareMixin):
    """
    Middleware that redirects the request to the API V1.
    Requests path starting with "/v1/" or "/v1/config/" are redirected to "/config/v1".
    """

    def process_request(self, request):
        new_path = request.path

        if request.path.startswith("/v1/config/"):
            new_path = request.path.replace("/v1/config/", "/config/v1/", 1)

        if request.path.startswith("/v1/"):
            new_path = request.path.replace("/v1/", "/config/v1/", 1)

        # Update the request path info
        setattr(request, "path", new_path)
        setattr(request, "path_info", new_path)
        # Resolve the new path to ensure it matches a valid view
        try:
            resolve(new_path)
        except Resolver404:
            return None  # If the new path does not resolve, let it 404 as usual

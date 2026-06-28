from django.http import HttpRequest


def get_axes_username(request, credentials):
    return credentials.get("email")


def get_lockout_parameters(request_or_attempt, credentials):
    if isinstance(request_or_attempt, HttpRequest):
        is_localhost = request_or_attempt.META.get("REMOTE_ADDR") == "127.0.0.1"
    else:
        is_localhost = request_or_attempt.axes_ip_address == "127.0.0.1"

    if is_localhost:
        return ["username"]

    return ["ip_address", "username"]

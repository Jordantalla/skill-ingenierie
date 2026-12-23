"""Erreurs destinées au client. Toute autre exception devient une 500 opaque."""


class ApiError(Exception):
    status = 400
    code = "bad_request"

    def __init__(self, detail: str, *, headers: dict | None = None):
        super().__init__(detail)
        self.detail = detail
        self.headers = headers or {}


class BadRequest(ApiError):
    pass


class Unauthorized(ApiError):
    status, code = 401, "unauthorized"

    def __init__(self, detail: str = "Authentification requise."):
        super().__init__(detail, headers={"WWW-Authenticate": "Bearer"})


class Forbidden(ApiError):
    status, code = 403, "forbidden"


class NotFound(ApiError):
    status, code = 404, "not_found"


class MethodNotAllowed(ApiError):
    status, code = 405, "method_not_allowed"


class Conflict(ApiError):
    status, code = 409, "conflict"


class PayloadTooLarge(ApiError):
    status, code = 413, "payload_too_large"


class TooManyRequests(ApiError):
    status, code = 429, "too_many_requests"

    def __init__(self, retry_after: int):
        super().__init__(
            "Trop de tentatives, réessayez plus tard.",
            headers={"Retry-After": str(retry_after)},
        )


class Unavailable(ApiError):
    status, code = 503, "unavailable"

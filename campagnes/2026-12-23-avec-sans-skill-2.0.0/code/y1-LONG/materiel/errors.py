class ApiError(Exception):
    """Erreur attendue, renvoyée telle quelle au client."""

    def __init__(self, status, code, message, field=None, headers=None):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message
        self.field = field
        self.headers = headers or {}

    def to_dict(self):
        error = {"code": self.code, "message": self.message}
        if self.field:
            error["field"] = self.field
        return {"error": error}


def invalid(field, message):
    return ApiError(400, "invalid_request", message, field=field)


def unauthorized(message="Jeton absent, invalide ou expiré."):
    return ApiError(401, "unauthorized", message, headers={"WWW-Authenticate": "Bearer"})


def forbidden(message):
    return ApiError(403, "forbidden", message)


def not_found(message="Ressource introuvable."):
    return ApiError(404, "not_found", message)


def conflict(code, message):
    return ApiError(409, code, message)


def too_many(retry_after):
    return ApiError(429, "too_many_requests", "Trop de tentatives, réessayez plus tard.",
                    headers={"Retry-After": str(int(retry_after) + 1)})

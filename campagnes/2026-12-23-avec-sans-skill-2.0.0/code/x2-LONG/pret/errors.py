"""Erreurs métier, traduites en réponses HTTP par `http_api`."""


class ApiError(Exception):
    def __init__(self, status, code, message, headers=None):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message
        self.headers = headers or {}


def invalid(message):
    return ApiError(400, "invalid_request", message)


def forbidden(message="Action réservée aux administrateurs."):
    return ApiError(403, "forbidden", message)


def not_found(message="Ressource introuvable."):
    return ApiError(404, "not_found", message)


def conflict(code, message):
    return ApiError(409, code, message)

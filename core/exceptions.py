"""
Система обработки ошибок приложения.
"""


class VSHEException(Exception):
    """Базовое исключение приложения."""
    pass


class AuthenticationError(VSHEException):
    """Ошибка аутентификации."""
    pass


class APIError(VSHEException):
    """Ошибка при работе с API."""
    pass


class DatabaseError(VSHEException):
    """Ошибка при работе с базой данных."""
    pass


class ValidationError(VSHEException):
    """Ошибка валидации данных."""
    pass


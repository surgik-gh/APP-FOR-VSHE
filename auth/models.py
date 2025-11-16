"""
Модели для аутентификации и пользователей.
"""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional


class UserRole(str, Enum):
    """Роли пользователей в системе."""
    STUDENT = "student"  # Ученик
    TEACHER = "teacher"  # Учитель
    PARENT = "parent"  # Родитель
    ADMIN = "admin"  # Администрация


@dataclass
class User:
    """Модель пользователя."""
    id: Optional[int]
    username: str
    password_hash: str
    role: UserRole
    full_name: Optional[str] = None
    email: Optional[str] = None
    lesson_coins: int = 100  # Стартовый баланс
    rating_points: int = 0
    created_at: Optional[datetime] = None
    parent_id: Optional[int] = None  # Для учеников - ID родителя
    teacher_id: Optional[int] = None  # Для учеников - ID учителя
    class_number: Optional[int] = None  # Класс (для учеников)
    age: Optional[int] = None  # Возраст (для учеников)
    favorite_subject: Optional[str] = None  # Любимый предмет (для учеников)
    avatar_path: Optional[str] = None  # Путь к аватарке профиля
    
    def __post_init__(self):
        """Валидация данных пользователя."""
        if not self.username:
            raise ValueError("User must have username")
        if not self.password_hash:
            raise ValueError("User must have password_hash")
        if not isinstance(self.role, UserRole):
            if isinstance(self.role, str):
                self.role = UserRole(self.role)
            else:
                raise ValueError("Role must be UserRole enum")
    
    def to_dict(self) -> dict:
        """Преобразование в словарь для хранения в БД."""
        return {
            "id": self.id,
            "username": self.username,
            "password_hash": self.password_hash,
            "role": self.role.value,
            "full_name": self.full_name,
            "email": self.email,
            "lesson_coins": self.lesson_coins,
            "rating_points": self.rating_points,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "parent_id": self.parent_id,
            "teacher_id": self.teacher_id,
            "class_number": self.class_number,
            "age": self.age,
            "favorite_subject": self.favorite_subject,
            "avatar_path": self.avatar_path,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "User":
        """Создание из словаря БД."""
        created_at = None
        if data.get("created_at"):
            created_at = datetime.fromisoformat(data["created_at"])
        
        return cls(
            id=data.get("id"),
            username=data["username"],
            password_hash=data["password_hash"],
            role=UserRole(data["role"]),
            full_name=data.get("full_name"),
            email=data.get("email"),
            lesson_coins=data.get("lesson_coins", 100),
            rating_points=data.get("rating_points", 0),
            created_at=created_at,
            parent_id=data.get("parent_id"),
            teacher_id=data.get("teacher_id"),
            class_number=data.get("class_number"),
            age=data.get("age"),
            favorite_subject=data.get("favorite_subject"),
            avatar_path=data.get("avatar_path"),
        )


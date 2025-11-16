"""
Модели для геймификации (достижения, рейтинг).
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from enum import Enum


class AchievementType(str, Enum):
    """Типы достижений."""
    FIRST_LESSON = "first_lesson"  # Первый урок
    PERFECT_QUIZ = "perfect_quiz"  # Идеальная викторина (100%)
    QUIZ_STREAK = "quiz_streak"  # Серия правильных ответов
    LESSONS_COMPLETED = "lessons_completed"  # Количество завершенных уроков
    COINS_EARNED = "coins_earned"  # Накоплено монет
    RATING_MILESTONE = "rating_milestone"  # Достигнут рейтинг


@dataclass
class Achievement:
    """Модель достижения."""
    id: Optional[int] = None
    name: str = ""
    description: str = ""
    icon: str = "🏆"  # Эмодзи или иконка
    achievement_type: AchievementType = AchievementType.FIRST_LESSON
    requirement_value: int = 1  # Значение для получения достижения (например, 10 уроков)
    coins_reward: int = 15  # Награда в LessonCoin
    
    def to_dict(self) -> dict:
        """Преобразование в словарь для хранения в БД."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "icon": self.icon,
            "achievement_type": self.achievement_type.value,
            "requirement_value": self.requirement_value,
            "coins_reward": self.coins_reward,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Achievement":
        """Создание из словаря БД."""
        return cls(
            id=data.get("id"),
            name=data.get("name", ""),
            description=data.get("description", ""),
            icon=data.get("icon", "🏆"),
            achievement_type=AchievementType(data.get("achievement_type", AchievementType.FIRST_LESSON.value)),
            requirement_value=data.get("requirement_value", 1),
            coins_reward=data.get("coins_reward", 15),
        )


@dataclass
class UserAchievement:
    """Модель достижения пользователя."""
    id: Optional[int] = None
    user_id: int = 0
    achievement_id: int = 0
    unlocked_at: Optional[datetime] = None
    coins_awarded: bool = False  # Флаг, были ли начислены монеты
    
    def to_dict(self) -> dict:
        """Преобразование в словарь для хранения в БД."""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "achievement_id": self.achievement_id,
            "unlocked_at": self.unlocked_at.isoformat() if self.unlocked_at else None,
            "coins_awarded": self.coins_awarded,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "UserAchievement":
        """Создание из словаря БД."""
        unlocked_at = None
        if data.get("unlocked_at"):
            unlocked_at = datetime.fromisoformat(data["unlocked_at"])
        
        return cls(
            id=data.get("id"),
            user_id=data.get("user_id", 0),
            achievement_id=data.get("achievement_id", 0),
            unlocked_at=unlocked_at,
            coins_awarded=bool(data.get("coins_awarded", False)),
        )


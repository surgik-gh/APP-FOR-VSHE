"""
Модуль геймификации (достижения, рейтинг).
"""
from gamification.models import Achievement, UserAchievement, AchievementType
from gamification.repository import GamificationRepository
from gamification.service import GamificationService

__all__ = [
    "Achievement",
    "UserAchievement",
    "AchievementType",
    "GamificationRepository",
    "GamificationService",
]

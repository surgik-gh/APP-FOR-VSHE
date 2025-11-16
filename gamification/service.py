"""
Сервис для работы с геймификацией.
"""
from typing import List, Optional
from core.exceptions import ValidationError
from gamification.models import Achievement, UserAchievement, AchievementType
from gamification.repository import GamificationRepository
from auth.service import AuthService
from lessons.repository import LessonRepository


class GamificationService:
    """Сервис для работы с геймификацией."""
    
    def __init__(self):
        """Инициализация сервиса."""
        self.repository = GamificationRepository()
        self.auth_service = AuthService()
        self.lesson_repository = LessonRepository()
    
    def check_and_unlock_achievements(
        self, 
        user_id: int, 
        achievement_type: AchievementType, 
        current_value: int
    ) -> List[Achievement]:
        """
        Проверка и разблокировка достижений по типу и текущему значению.
        
        Args:
            user_id: ID пользователя
            achievement_type: Тип достижения
            current_value: Текущее значение для проверки
            
        Returns:
            Список разблокированных достижений
        """
        # Получаем все достижения данного типа
        all_achievements = self.repository.get_all_achievements()
        type_achievements = [
            a for a in all_achievements 
            if a.achievement_type == achievement_type and current_value >= a.requirement_value
        ]
        
        unlocked = []
        for achievement in type_achievements:
            # Проверяем, не разблокировано ли уже
            if not self.repository.has_achievement(user_id, achievement.id):
                # Разблокируем достижение
                user_achievement = self.repository.unlock_achievement(user_id, achievement.id)
                
                # Начисляем монеты, если еще не начисляли
                if not user_achievement.coins_awarded:
                    self.auth_service.add_user_coins(user_id, achievement.coins_reward)
                    self.repository.mark_coins_awarded(user_achievement.id)
                
                unlocked.append(achievement)
        
        return unlocked
    
    def check_first_lesson_achievement(self, user_id: int) -> Optional[Achievement]:
        """
        Проверка достижения "Первый урок".
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Разблокированное достижение или None
        """
        lessons = self.lesson_repository.get_user_lessons(user_id, limit=1)
        if lessons:
            unlocked = self.check_and_unlock_achievements(
                user_id, 
                AchievementType.FIRST_LESSON, 
                1
            )
            return unlocked[0] if unlocked else None
        return None
    
    def check_perfect_quiz_achievement(
        self, 
        user_id: int, 
        correct_answers: int, 
        total_questions: int
    ) -> Optional[Achievement]:
        """
        Проверка достижения "Идеальная викторина".
        
        Args:
            user_id: ID пользователя
            correct_answers: Количество правильных ответов
            total_questions: Всего вопросов
            
        Returns:
            Разблокированное достижение или None
        """
        if total_questions > 0 and correct_answers == total_questions:
            unlocked = self.check_and_unlock_achievements(
                user_id,
                AchievementType.PERFECT_QUIZ,
                1
            )
            return unlocked[0] if unlocked else None
        return None
    
    def check_quiz_streak_achievement(
        self, 
        user_id: int, 
        streak: int
    ) -> Optional[Achievement]:
        """
        Проверка достижения "Серия правильных ответов".
        
        Args:
            user_id: ID пользователя
            streak: Текущая серия правильных ответов
            
        Returns:
            Разблокированное достижение или None
        """
        if streak >= 5:
            unlocked = self.check_and_unlock_achievements(
                user_id,
                AchievementType.QUIZ_STREAK,
                streak
            )
            return unlocked[0] if unlocked else None
        return None
    
    def check_lessons_completed_achievement(self, user_id: int) -> List[Achievement]:
        """
        Проверка достижений по количеству завершенных уроков.
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Список разблокированных достижений
        """
        lessons = self.lesson_repository.get_user_lessons(user_id, limit=1000)
        completed_count = sum(1 for lesson in lessons if lesson.status.value == "completed")
        
        if completed_count > 0:
            return self.check_and_unlock_achievements(
                user_id,
                AchievementType.LESSONS_COMPLETED,
                completed_count
            )
        return []
    
    def check_coins_earned_achievement(self, user_id: int) -> List[Achievement]:
        """
        Проверка достижений по накопленным монетам.
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Список разблокированных достижений
        """
        user = self.auth_service.get_user(user_id)
        if not user:
            return []
        
        if user.lesson_coins > 0:
            return self.check_and_unlock_achievements(
                user_id,
                AchievementType.COINS_EARNED,
                user.lesson_coins
            )
        return []
    
    def check_rating_milestone_achievement(self, user_id: int) -> List[Achievement]:
        """
        Проверка достижений по рейтингу.
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Список разблокированных достижений
        """
        user = self.auth_service.get_user(user_id)
        if not user:
            return []
        
        if user.rating_points > 0:
            return self.check_and_unlock_achievements(
                user_id,
                AchievementType.RATING_MILESTONE,
                user.rating_points
            )
        return []
    
    def get_user_achievements(self, user_id: int) -> List[tuple[UserAchievement, Achievement]]:
        """
        Получение достижений пользователя с полной информацией.
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Список кортежей (UserAchievement, Achievement)
        """
        user_achievements = self.repository.get_user_achievements(user_id)
        result = []
        
        for user_achievement in user_achievements:
            achievement = self.repository.get_achievement(user_achievement.achievement_id)
            if achievement:
                result.append((user_achievement, achievement))
        
        return result
    
    def get_leaderboard(self, limit: int = 100) -> List[dict]:
        """
        Получение таблицы лидеров.
        
        Args:
            limit: Максимальное количество пользователей
            
        Returns:
            Список словарей с данными пользователей
        """
        return self.repository.get_leaderboard(limit)
    
    def get_user_rank(self, user_id: int) -> Optional[int]:
        """
        Получение позиции пользователя в рейтинге.
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Позиция в рейтинге (1-based) или None
        """
        leaderboard = self.get_leaderboard(limit=1000)
        for index, entry in enumerate(leaderboard, start=1):
            if entry["id"] == user_id:
                return index
        return None


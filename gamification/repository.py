"""
Репозиторий для работы с геймификацией в базе данных.
"""
import sqlite3
from typing import Optional, List
from datetime import datetime
from core.config import Config
from core.exceptions import DatabaseError
from gamification.models import Achievement, UserAchievement, AchievementType


class GamificationRepository:
    """Репозиторий для работы с геймификацией."""
    
    def __init__(self, db_path: str = None):
        """
        Инициализация репозитория.
        
        Args:
            db_path: Путь к файлу базы данных
        """
        self.db_path = db_path or Config.DATABASE_PATH
        self._init_database()
    
    def _get_connection(self) -> sqlite3.Connection:
        """
        Получение соединения с базой данных.
        
        Returns:
            Соединение с БД
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def _init_database(self) -> None:
        """Инициализация структуры базы данных для геймификации."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Таблица достижений
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS achievements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT NOT NULL,
                icon TEXT NOT NULL DEFAULT '🏆',
                achievement_type TEXT NOT NULL,
                requirement_value INTEGER NOT NULL DEFAULT 1,
                coins_reward INTEGER NOT NULL DEFAULT 15
            )
        """)
        
        # Таблица достижений пользователей
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_achievements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                achievement_id INTEGER NOT NULL,
                unlocked_at TEXT NOT NULL,
                coins_awarded INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (achievement_id) REFERENCES achievements(id) ON DELETE CASCADE,
                UNIQUE(user_id, achievement_id)
            )
        """)
        
        # Создаем базовые достижения, если их еще нет
        self._create_default_achievements(cursor)
        
        conn.commit()
        conn.close()
    
    def _create_default_achievements(self, cursor: sqlite3.Cursor) -> None:
        """Создание достижений по умолчанию."""
        default_achievements = [
            ("Первый шаг", "Пройди свой первый урок", "🎯", AchievementType.FIRST_LESSON, 1, 15),
            ("Отличник", "Пройди викторину на 100%", "⭐", AchievementType.PERFECT_QUIZ, 1, 15),
            ("Серия побед", "Ответь правильно на 5 вопросов подряд", "🔥", AchievementType.QUIZ_STREAK, 5, 15),
            ("Ученик", "Заверши 5 уроков", "📚", AchievementType.LESSONS_COMPLETED, 5, 15),
            ("Опытный ученик", "Заверши 10 уроков", "🎓", AchievementType.LESSONS_COMPLETED, 10, 15),
            ("Мастер", "Заверши 25 уроков", "👑", AchievementType.LESSONS_COMPLETED, 25, 15),
            ("Богач", "Накопи 100 LessonCoin", "💰", AchievementType.COINS_EARNED, 100, 15),
            ("Миллионер", "Накопи 500 LessonCoin", "💎", AchievementType.COINS_EARNED, 500, 15),
            ("Новичок рейтинга", "Достигни 100 очков рейтинга", "🏅", AchievementType.RATING_MILESTONE, 100, 15),
            ("Чемпион", "Достигни 500 очков рейтинга", "🥇", AchievementType.RATING_MILESTONE, 500, 15),
        ]
        
        for name, description, icon, achievement_type, requirement_value, coins_reward in default_achievements:
            # Проверяем, существует ли уже такое достижение
            existing = cursor.execute(
                "SELECT id FROM achievements WHERE name = ? AND achievement_type = ? AND requirement_value = ?",
                (name, achievement_type.value, requirement_value)
            ).fetchone()
            
            if not existing:
                cursor.execute("""
                    INSERT INTO achievements (name, description, icon, achievement_type, requirement_value, coins_reward)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (name, description, icon, achievement_type.value, requirement_value, coins_reward))
    
    def create_achievement(self, achievement: Achievement) -> Achievement:
        """
        Создание нового достижения.
        
        Args:
            achievement: Достижение для создания
            
        Returns:
            Созданное достижение с ID
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO achievements (name, description, icon, achievement_type, requirement_value, coins_reward)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                achievement.name,
                achievement.description,
                achievement.icon,
                achievement.achievement_type.value,
                achievement.requirement_value,
                achievement.coins_reward
            ))
            
            achievement.id = cursor.lastrowid
            conn.commit()
            return achievement
        except sqlite3.Error as e:
            conn.rollback()
            raise DatabaseError(f"Ошибка при создании достижения: {str(e)}")
        finally:
            conn.close()
    
    def get_achievement(self, achievement_id: int) -> Optional[Achievement]:
        """
        Получение достижения по ID.
        
        Args:
            achievement_id: ID достижения
            
        Returns:
            Достижение или None
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            row = cursor.execute(
                "SELECT * FROM achievements WHERE id = ?", (achievement_id,)
            ).fetchone()
            
            if not row:
                return None
            
            return self._row_to_achievement(row)
        finally:
            conn.close()
    
    def get_achievement_by_type_and_value(
        self, 
        achievement_type: AchievementType, 
        requirement_value: int
    ) -> Optional[Achievement]:
        """
        Получение достижения по типу и значению требования.
        
        Args:
            achievement_type: Тип достижения
            requirement_value: Значение требования
            
        Returns:
            Достижение или None
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            row = cursor.execute(
                "SELECT * FROM achievements WHERE achievement_type = ? AND requirement_value = ?",
                (achievement_type.value, requirement_value)
            ).fetchone()
            
            if not row:
                return None
            
            return self._row_to_achievement(row)
        finally:
            conn.close()
    
    def get_all_achievements(self) -> List[Achievement]:
        """
        Получение всех достижений.
        
        Returns:
            Список всех достижений
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            rows = cursor.execute("SELECT * FROM achievements ORDER BY achievement_type, requirement_value").fetchall()
            return [self._row_to_achievement(row) for row in rows]
        finally:
            conn.close()
    
    def get_user_achievements(self, user_id: int) -> List[UserAchievement]:
        """
        Получение достижений пользователя.
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Список достижений пользователя
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            rows = cursor.execute(
                "SELECT * FROM user_achievements WHERE user_id = ? ORDER BY unlocked_at DESC",
                (user_id,)
            ).fetchall()
            
            return [self._row_to_user_achievement(row) for row in rows]
        finally:
            conn.close()
    
    def has_achievement(self, user_id: int, achievement_id: int) -> bool:
        """
        Проверка, есть ли у пользователя достижение.
        
        Args:
            user_id: ID пользователя
            achievement_id: ID достижения
            
        Returns:
            True, если достижение есть
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            row = cursor.execute(
                "SELECT id FROM user_achievements WHERE user_id = ? AND achievement_id = ?",
                (user_id, achievement_id)
            ).fetchone()
            
            return row is not None
        finally:
            conn.close()
    
    def unlock_achievement(self, user_id: int, achievement_id: int) -> UserAchievement:
        """
        Разблокировка достижения для пользователя.
        
        Args:
            user_id: ID пользователя
            achievement_id: ID достижения
            
        Returns:
            Разблокированное достижение пользователя
            
        Raises:
            DatabaseError: При ошибке работы с БД
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            # Проверяем, не разблокировано ли уже
            existing = cursor.execute(
                "SELECT id FROM user_achievements WHERE user_id = ? AND achievement_id = ?",
                (user_id, achievement_id)
            ).fetchone()
            
            if existing:
                # Возвращаем существующее
                row = cursor.execute(
                    "SELECT * FROM user_achievements WHERE id = ?", (existing["id"],)
                ).fetchone()
                return self._row_to_user_achievement(row)
            
            unlocked_at = datetime.now()
            cursor.execute("""
                INSERT INTO user_achievements (user_id, achievement_id, unlocked_at, coins_awarded)
                VALUES (?, ?, ?, ?)
            """, (user_id, achievement_id, unlocked_at.isoformat(), 0))
            
            user_achievement = UserAchievement(
                id=cursor.lastrowid,
                user_id=user_id,
                achievement_id=achievement_id,
                unlocked_at=unlocked_at,
                coins_awarded=False
            )
            
            conn.commit()
            return user_achievement
        except sqlite3.Error as e:
            conn.rollback()
            raise DatabaseError(f"Ошибка при разблокировке достижения: {str(e)}")
        finally:
            conn.close()
    
    def mark_coins_awarded(self, user_achievement_id: int) -> None:
        """
        Отметка, что монеты за достижение были начислены.
        
        Args:
            user_achievement_id: ID достижения пользователя
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE user_achievements 
                SET coins_awarded = 1 
                WHERE id = ?
            """, (user_achievement_id,))
            
            conn.commit()
        except sqlite3.Error as e:
            conn.rollback()
            raise DatabaseError(f"Ошибка при обновлении достижения: {str(e)}")
        finally:
            conn.close()
    
    def get_leaderboard(self, limit: int = 100) -> List[dict]:
        """
        Получение таблицы лидеров по рейтингу.
        
        Args:
            limit: Максимальное количество пользователей
            
        Returns:
            Список словарей с данными пользователей (id, username, rating_points)
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            rows = cursor.execute("""
                SELECT id, username, full_name, rating_points 
                FROM users 
                WHERE role = 'student'
                ORDER BY rating_points DESC 
                LIMIT ?
            """, (limit,)).fetchall()
            
            return [
                {
                    "id": row["id"],
                    "username": row["username"],
                    "full_name": row["full_name"],
                    "rating_points": row["rating_points"]
                }
                for row in rows
            ]
        finally:
            conn.close()
    
    def _row_to_achievement(self, row: sqlite3.Row) -> Achievement:
        """Преобразование строки БД в объект Achievement."""
        return Achievement(
            id=row["id"],
            name=row["name"],
            description=row["description"],
            icon=row["icon"],
            achievement_type=AchievementType(row["achievement_type"]),
            requirement_value=row["requirement_value"],
            coins_reward=row["coins_reward"]
        )
    
    def _row_to_user_achievement(self, row: sqlite3.Row) -> UserAchievement:
        """Преобразование строки БД в объект UserAchievement."""
        unlocked_at = None
        if row["unlocked_at"]:
            unlocked_at = datetime.fromisoformat(row["unlocked_at"])
        
        return UserAchievement(
            id=row["id"],
            user_id=row["user_id"],
            achievement_id=row["achievement_id"],
            unlocked_at=unlocked_at,
            coins_awarded=bool(row["coins_awarded"])
        )


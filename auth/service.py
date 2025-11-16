"""
Сервис аутентификации.
"""
from typing import Optional
from core.exceptions import AuthenticationError, ValidationError
from auth.models import User, UserRole
from auth.repository import UserRepository


class AuthService:
    """Сервис для работы с аутентификацией."""
    
    def __init__(self, repository: UserRepository = None):
        """
        Инициализация сервиса.
        
        Args:
            repository: Репозиторий пользователей
        """
        self.repository = repository or UserRepository()
    
    def register(self, username: str, password: str, role: UserRole,
                full_name: Optional[str] = None, email: Optional[str] = None,
                parent_id: Optional[int] = None, teacher_id: Optional[int] = None,
                class_number: Optional[int] = None, age: Optional[int] = None,
                favorite_subject: Optional[str] = None, avatar_path: Optional[str] = None) -> User:
        """
        Регистрация нового пользователя.
        
        Args:
            username: Имя пользователя
            password: Пароль
            role: Роль пользователя
            full_name: Полное имя
            email: Email
            parent_id: ID родителя (для учеников)
            teacher_id: ID учителя (для учеников)
            class_number: Класс (для учеников)
            age: Возраст (для учеников)
            favorite_subject: Любимый предмет (для учеников)
            avatar_path: Путь к аватарке профиля
            
        Returns:
            Созданный пользователь
            
        Raises:
            ValidationError: При ошибке валидации
        """
        # Валидация
        if not username or len(username) < 3:
            raise ValidationError("Имя пользователя должно содержать минимум 3 символа")
        
        if not password or len(password) < 6:
            raise ValidationError("Пароль должен содержать минимум 6 символов")
        
        try:
            return self.repository.create_user(
                username=username,
                password=password,
                role=role,
                full_name=full_name,
                email=email,
                parent_id=parent_id,
                teacher_id=teacher_id,
                class_number=class_number,
                age=age,
                favorite_subject=favorite_subject,
                avatar_path=avatar_path
            )
        except ValidationError:
            raise
        except Exception as e:
            raise ValidationError(f"Ошибка при регистрации: {str(e)}")
    
    def login(self, username: str, password: str) -> User:
        """
        Вход в систему.
        
        Args:
            username: Имя пользователя
            password: Пароль
            
        Returns:
            Аутентифицированный пользователь
            
        Raises:
            AuthenticationError: При ошибке аутентификации
        """
        if not username or not password:
            raise AuthenticationError("Имя пользователя и пароль обязательны")
        
        user = self.repository.authenticate(username, password)
        
        if not user:
            raise AuthenticationError("Неверное имя пользователя или пароль")
        
        return user
    
    def get_user(self, user_id: int) -> Optional[User]:
        """
        Получение пользователя по ID.
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Пользователь или None
        """
        return self.repository.get_user_by_id(user_id)
    
    def update_user_coins(self, user_id: int, coins: int) -> User:
        """
        Обновление баланса LessonCoin пользователя.
        
        Args:
            user_id: ID пользователя
            coins: Новый баланс
            
        Returns:
            Обновленный пользователь
        """
        user = self.repository.get_user_by_id(user_id)
        if not user:
            raise ValidationError("Пользователь не найден")
        
        user.lesson_coins = coins
        return self.repository.update_user(user)
    
    def add_user_coins(self, user_id: int, amount: int) -> User:
        """
        Добавление LessonCoin пользователю.
        
        Args:
            user_id: ID пользователя
            amount: Количество монет для добавления
            
        Returns:
            Обновленный пользователь
        """
        user = self.repository.get_user_by_id(user_id)
        if not user:
            raise ValidationError("Пользователь не найден")
        
        user.lesson_coins += amount
        return self.repository.update_user(user)
    
    def subtract_user_coins(self, user_id: int, amount: int) -> User:
        """
        Списание LessonCoin у пользователя.
        
        Args:
            user_id: ID пользователя
            amount: Количество монет для списания
            
        Returns:
            Обновленный пользователь
            
        Raises:
            ValidationError: Если недостаточно монет
        """
        user = self.repository.get_user_by_id(user_id)
        if not user:
            raise ValidationError("Пользователь не найден")
        
        if user.lesson_coins < amount:
            raise ValidationError(f"Недостаточно LessonCoin. Требуется: {amount}, доступно: {user.lesson_coins}")
        
        user.lesson_coins -= amount
        return self.repository.update_user(user)
    
    def update_user_rating(self, user_id: int, points: int) -> User:
        """
        Обновление рейтинга пользователя.
        
        Args:
            user_id: ID пользователя
            points: Новый рейтинг
            
        Returns:
            Обновленный пользователь
        """
        user = self.repository.get_user_by_id(user_id)
        if not user:
            raise ValidationError("Пользователь не найден")
        
        user.rating_points = points
        return self.repository.update_user(user)
    
    def add_user_rating(self, user_id: int, amount: int) -> User:
        """
        Добавление очков рейтинга пользователю.
        
        Args:
            user_id: ID пользователя
            amount: Количество очков для добавления
            
        Returns:
            Обновленный пользователь
        """
        user = self.repository.get_user_by_id(user_id)
        if not user:
            raise ValidationError("Пользователь не найден")
        
        user.rating_points += amount
        return self.repository.update_user(user)


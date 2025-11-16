"""
Главный класс приложения VSHE.
"""
import flet as ft
from typing import Optional
from core.config import Config
from auth.models import User
from ui.screens.welcome_screen import WelcomeScreen
from ui.screens.main_screen import MainScreen
from ui.screens.login_screen import LoginScreen
from ui.screens.register_screen import RegisterScreen
from ui.screens.profile_screen import ProfileScreen
from ui.screens.lesson_input_screen import LessonInputScreen
from ui.screens.lesson_screen import LessonScreen
from ui.screens.quiz_screen import QuizScreen
from ui.screens.quiz_results_screen import QuizResultsScreen
from ui.screens.leaderboard_screen import LeaderboardScreen
from ui.screens.teacher_screen import TeacherScreen
from ui.screens.parent_screen import ParentScreen
from ui.screens.admin_screen import AdminScreen
from ui.screens.teacher_lessons_screen import TeacherLessonsScreen
from ui.components.navigation import NavigationBar
from experts.models import DEFAULT_EXPERTS
from experts.repository import ExpertRepository
from auth.models import UserRole


class VSHEApp:
    """Главный класс приложения."""
    
    def __init__(self, page: ft.Page):
        """
        Инициализация приложения.
        
        Args:
            page: Страница Flet
        """
        self.page = page
        self.current_expert: Optional[str] = None
        self.current_user: Optional[User] = None
        # Загружаем экспертов из базы данных
        expert_repo = ExpertRepository()
        db_experts = expert_repo.get_all_experts()
        self.experts = db_experts if db_experts else DEFAULT_EXPERTS
        self._setup_page()
        self._setup_theme()
        self._init_navigation()
        
    def _setup_page(self) -> None:
        """Настройка страницы."""
        self.page.title = Config.APP_TITLE
        self.page.window.width = Config.APP_WIDTH
        self.page.window.height = Config.APP_HEIGHT
        self.page.window.min_width = 400  # Минимальная ширина для мобильных устройств
        self.page.window.min_height = 500  # Минимальная высота для мобильных устройств
        self.page.padding = 0
        self.page.spacing = 0
        # Включаем адаптивность
        self.page.window.resizable = True
        
    def _setup_theme(self) -> None:
        """Настройка темы приложения."""
        self.page.theme_mode = ft.ThemeMode.LIGHT
        self.page.theme = ft.Theme(
            color_scheme_seed=Config.COLORS["primary"],
            font_family="Poppins",
        )
        
    def _init_navigation(self) -> None:
        """Инициализация навигации."""
        # Показываем экран входа, если пользователь не авторизован
        if not self.current_user:
            self.show_login_screen()
        else:
            self.show_welcome_screen()
    
    def set_current_user(self, user: User) -> None:
        """
        Установка текущего пользователя.
        
        Args:
            user: Пользователь
        """
        self.current_user = user
    
    def show_login_screen(self) -> None:
        """Показать экран входа."""
        login = LoginScreen(self)
        self.page.clean()
        self.page.add(login.build())
        self.page.update()
    
    def show_register_screen(self) -> None:
        """Показать экран регистрации."""
        register = RegisterScreen(self)
        self.page.clean()
        self.page.add(register.build())
        self.page.update()
        
    def show_welcome_screen(self) -> None:
        """Показать экран приветствия и выбора эксперта."""
        if not self.current_user:
            self.show_login_screen()
            return
        
        # Показываем разные экраны в зависимости от роли
        if self.current_user.role == UserRole.TEACHER:
            self.show_teacher_screen()
        elif self.current_user.role == UserRole.PARENT:
            self.show_parent_screen()
        elif self.current_user.role == UserRole.ADMIN:
            self.show_admin_screen()
        else:
            # Для учеников показываем выбор эксперта
            welcome = WelcomeScreen(self)
            self.page.clean()
            self.page.add(welcome.build())
            self.page.update()
        
    def show_main_screen(self, expert_id: Optional[str]) -> None:
        """
        Показать главный экран ученика.
        
        Args:
            expert_id: ID выбранного эксперта (может быть None)
        """
        if not self.current_user:
            self.show_login_screen()
            return
        
        self.current_expert = expert_id
        main = MainScreen(self, expert_id)
        self.page.clean()
        self.page.add(main.build())
        self.page.update()
    
    def show_profile_screen(self) -> None:
        """Показать экран профиля."""
        if not self.current_user:
            self.show_login_screen()
            return
        
        profile = ProfileScreen(self, self.current_user)
        self.page.clean()
        self.page.add(profile.build())
        self.page.update()
    
    def logout(self) -> None:
        """Выход из аккаунта."""
        self.current_user = None
        self.current_expert = None
        self.show_login_screen()
    
    def show_lesson_input_screen(self, expert_id: str, theme: str = None) -> None:
        """
        Показать экран ввода урока.
        
        Args:
            expert_id: ID эксперта
            theme: Предзаполненная тема урока (опционально)
        """
        if not self.current_user:
            self.show_login_screen()
            return
        
        lesson_input = LessonInputScreen(self, expert_id)
        if theme:
            lesson_input.input_field.value = theme
            lesson_input.input_field.disabled = True
        self.page.clean()
        self.page.add(lesson_input.build())
        self.page.update()
    
    def show_teacher_lessons_screen(self) -> None:
        """Показать экран уроков от учителя."""
        if not self.current_user:
            self.show_login_screen()
            return
        
        teacher_lessons = TeacherLessonsScreen(self)
        self.page.clean()
        self.page.add(teacher_lessons.build())
        self.page.update()
    
    def show_lesson_screen(self, lesson_id: int) -> None:
        """
        Показать экран урока.
        
        Args:
            lesson_id: ID урока
        """
        if not self.current_user:
            self.show_login_screen()
            return
        
        lesson = LessonScreen(self, lesson_id)
        self.page.clean()
        self.page.add(lesson.build())
        self.page.update()
    
    def show_quiz_screen(self, lesson_id: int) -> None:
        """
        Показать экран викторины.
        
        Args:
            lesson_id: ID урока
        """
        if not self.current_user:
            self.show_login_screen()
            return
        
        quiz = QuizScreen(self, lesson_id)
        self.page.clean()
        self.page.add(quiz.build())
        self.page.update()
    
    def show_quiz_results_screen(self, lesson_id: int) -> None:
        """
        Показать экран результатов викторины.
        
        Args:
            lesson_id: ID урока
        """
        if not self.current_user:
            self.show_login_screen()
            return
        
        results = QuizResultsScreen(self, lesson_id)
        self.page.clean()
        self.page.add(results.build())
        self.page.update()
    
    def show_leaderboard_screen(self) -> None:
        """Показать экран рейтинга."""
        if not self.current_user:
            self.show_login_screen()
            return
        
        leaderboard = LeaderboardScreen(self)
        self.page.clean()
        self.page.add(leaderboard.build())
        self.page.update()
    
    def show_teacher_screen(self) -> None:
        """Показать экран учителя."""
        if not self.current_user:
            self.show_login_screen()
            return
        
        if self.current_user.role != UserRole.TEACHER:
            self.show_welcome_screen()
            return
        
        teacher = TeacherScreen(self)
        self.page.clean()
        self.page.add(teacher.build())
        self.page.update()
    
    def show_parent_screen(self) -> None:
        """Показать экран родителя."""
        if not self.current_user:
            self.show_login_screen()
            return
        
        if self.current_user.role != UserRole.PARENT:
            self.show_welcome_screen()
            return
        
        from ui.screens.parent_screen import ParentScreen
        parent = ParentScreen(self)
        self.page.clean()
        self.page.add(parent.build())
        self.page.update()
    
    def show_admin_screen(self) -> None:
        """Показать экран администрации."""
        if not self.current_user:
            self.show_login_screen()
            return
        
        if self.current_user.role != UserRole.ADMIN:
            self.show_welcome_screen()
            return
        
        admin = AdminScreen(self)
        self.page.clean()
        self.page.add(admin.build())
        self.page.update()
        
    def run(self) -> None:
        """Запуск приложения."""
        self.page.update()


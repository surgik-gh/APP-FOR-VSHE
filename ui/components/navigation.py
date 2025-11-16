"""
Компоненты навигации.
"""
import flet as ft
from core.config import Config


class NavigationBar:
    """Нижняя панель навигации."""
    
    def __init__(self, on_navigate=None):
        """
        Инициализация панели навигации.
        
        Args:
            on_navigate: Callback функция для навигации
        """
        self.on_navigate = on_navigate
        
    def build(self) -> ft.Container:
        """
        Построение панели навигации.
        
        Returns:
            Контейнер с панелью навигации
        """
        return ft.Container(
            content=ft.Row(
                controls=[
                    self._build_nav_item(ft.icons.HOME, "Главная", "home"),
                    self._build_nav_item(ft.icons.BOOK, "Уроки", "lessons"),
                    self._build_nav_item(ft.icons.QUIZ, "Викторины", "quizzes"),
                    self._build_nav_item(ft.icons.PERSON, "Профиль", "profile"),
                ],
                alignment=ft.MainAxisAlignment.SPACE_AROUND,
            ),
            padding=ft.padding.all(15),
            bgcolor=ft.colors.WHITE,
            border=ft.border.only(
                top=ft.BorderSide(1, Config.COLORS["light"])
            ),
        )
        
    def _build_nav_item(self, icon, label: str, route: str) -> ft.Container:
        """
        Построение элемента навигации.
        
        Args:
            icon: Иконка
            label: Подпись
            route: Маршрут
            
        Returns:
            Контейнер с элементом навигации
        """
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Icon(icon, size=24, color=Config.COLORS["primary"]),
                    ft.Text(label, size=12, color=Config.COLORS["dark"]),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=5,
            ),
            on_click=lambda e, r=route: self._on_item_click(r),
            padding=ft.padding.all(10),
            border_radius=10,
        )
        
    def _on_item_click(self, route: str) -> None:
        """
        Обработчик клика по элементу навигации.
        
        Args:
            route: Маршрут
        """
        if self.on_navigate:
            self.on_navigate(route)


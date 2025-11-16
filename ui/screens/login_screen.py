"""
Экран входа в систему.
"""
import flet as ft
from typing import TYPE_CHECKING
from core.config import Config
from core.exceptions import AuthenticationError
from auth.service import AuthService
from auth.models import UserRole

if TYPE_CHECKING:
    from ui.app import VSHEApp


class LoginScreen:
    """Экран входа в систему."""
    
    def __init__(self, app: "VSHEApp"):
        """
        Инициализация экрана.
        
        Args:
            app: Экземпляр главного приложения
        """
        self.app = app
        self.auth_service = AuthService()
        self.username_field = ft.TextField(
            label="Имя пользователя",
            hint_text="Введите имя пользователя",
            prefix_icon=ft.icons.PERSON,
            width=400,
            autofocus=True,
        )
        self.password_field = ft.TextField(
            label="Пароль",
            hint_text="Введите пароль",
            prefix_icon=ft.icons.LOCK,
            password=True,
            can_reveal_password=True,
            width=400,
        )
        self.error_text = ft.Text(
            "",
            color=Config.COLORS["error"],
            size=14,
            visible=False,
        )
        self.login_button = ft.ElevatedButton(
            "Войти",
            icon=ft.icons.LOGIN,
            width=400,
            height=50,
            style=ft.ButtonStyle(
                color=ft.colors.WHITE,
                bgcolor=Config.COLORS["primary"],
            ),
            on_click=self._on_login_click,
        )
        
    def build(self) -> ft.Container:
        """
        Построение UI экрана.
        
        Returns:
            Контейнер с содержимым экрана
        """
        return ft.Container(
            content=ft.Column(
                controls=[
                    self._build_header(),
                    self._build_form(),
                    self._build_footer(),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=30,
            ),
            padding=ft.padding.all(40),
            gradient=ft.LinearGradient(
                begin=ft.alignment.top_left,
                end=ft.alignment.bottom_right,
                colors=[
                    Config.COLORS["light"],
                    "#E8F4F8",
                ],
            ),
            expand=True,
            alignment=ft.alignment.center,
        )
    
    def _build_header(self) -> ft.Container:
        """Построение заголовка."""
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(
                        "VSHE",
                        size=64,
                        weight=ft.FontWeight.BOLD,
                        color=Config.COLORS["primary"],
                    ),
                    ft.Text(
                        "Вход в систему",
                        size=28,
                        weight=ft.FontWeight.BOLD,
                        color=Config.COLORS["dark"],
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=10,
            ),
            padding=ft.padding.only(bottom=20),
        )
    
    def _build_form(self) -> ft.Container:
        """Построение формы входа."""
        return ft.Container(
            content=ft.Column(
                controls=[
                    self.username_field,
                    self.password_field,
                    self.error_text,
                    self.login_button,
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=20,
            ),
            padding=ft.padding.all(30),
            border_radius=20,
            bgcolor=ft.colors.WHITE,
            shadow=ft.BoxShadow(
                spread_radius=1,
                blur_radius=15,
                color=ft.colors.with_opacity(0.1, ft.colors.BLACK),
                offset=ft.Offset(0, 5),
            ),
        )
    
    def _build_footer(self) -> ft.Container:
        """Построение футера с ссылкой на регистрацию."""
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Text(
                        "Нет аккаунта? ",
                        size=16,
                        color=Config.COLORS["dark"],
                    ),
                    ft.TextButton(
                        "Зарегистрироваться",
                        on_click=lambda _: self.app.show_register_screen(),
                        style=ft.ButtonStyle(
                            color=Config.COLORS["primary"],
                        ),
                    ),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
            ),
        )
    
    def _on_login_click(self, e: ft.ControlEvent) -> None:
        """
        Обработчик нажатия на кнопку входа.
        
        Args:
            e: Событие клика
        """
        username = self.username_field.value
        password = self.password_field.value
        
        if not username or not password:
            self._show_error("Заполните все поля")
            return
        
        try:
            user = self.auth_service.login(username, password)
            self.app.set_current_user(user)
            self.app.show_main_screen(None)  # Пока без эксперта
        except AuthenticationError as ex:
            self._show_error(str(ex))
        except Exception as ex:
            self._show_error(f"Ошибка: {str(ex)}")
    
    def _show_error(self, message: str) -> None:
        """
        Отображение ошибки.
        
        Args:
            message: Текст ошибки
        """
        self.error_text.value = message
        self.error_text.visible = True
        self.error_text.update()


"""
Экран регистрации.
"""
import flet as ft
from typing import TYPE_CHECKING
from core.config import Config
from core.exceptions import ValidationError
from auth.service import AuthService
from auth.models import UserRole

if TYPE_CHECKING:
    from ui.app import VSHEApp


class RegisterScreen:
    """Экран регистрации."""
    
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
            hint_text="Минимум 3 символа",
            prefix_icon=ft.icons.PERSON,
            width=400,
            autofocus=True,
        )
        self.password_field = ft.TextField(
            label="Пароль",
            hint_text="Минимум 6 символов",
            prefix_icon=ft.icons.LOCK,
            password=True,
            can_reveal_password=True,
            width=400,
        )
        self.confirm_password_field = ft.TextField(
            label="Подтвердите пароль",
            hint_text="Повторите пароль",
            prefix_icon=ft.icons.LOCK_OUTLINE,
            password=True,
            can_reveal_password=True,
            width=400,
        )
        self.full_name_field = ft.TextField(
            label="Полное имя (необязательно)",
            hint_text="Ваше имя",
            prefix_icon=ft.icons.BADGE,
            width=400,
        )
        self.email_field = ft.TextField(
            label="Email (необязательно)",
            hint_text="your@email.com",
            prefix_icon=ft.icons.EMAIL,
            width=400,
        )
        self.role_dropdown = ft.Dropdown(
            label="Роль",
            hint_text="Выберите роль",
            prefix_icon=ft.icons.ACCOUNT_CIRCLE,
            width=400,
            options=[
                ft.dropdown.Option(UserRole.STUDENT.value, "Ученик"),
                ft.dropdown.Option(UserRole.TEACHER.value, "Учитель"),
                ft.dropdown.Option(UserRole.PARENT.value, "Родитель"),
            ],
            value=UserRole.STUDENT.value,
            on_change=self._on_role_change,
        )
        self.class_number_field = ft.TextField(
            label="Класс",
            hint_text="Например: 5",
            prefix_icon=ft.icons.SCHOOL,
            width=400,
            keyboard_type=ft.KeyboardType.NUMBER,
            visible=True,  # По умолчанию видим для ученика
        )
        self.age_field = ft.TextField(
            label="Возраст",
            hint_text="Например: 11",
            prefix_icon=ft.icons.CAKE,
            width=400,
            keyboard_type=ft.KeyboardType.NUMBER,
            visible=True,  # По умолчанию видим для ученика
        )
        self.favorite_subject_field = ft.TextField(
            label="Любимый предмет",
            hint_text="Например: Математика",
            prefix_icon=ft.icons.BOOK,
            width=400,
            visible=True,  # По умолчанию видим для ученика
        )
        self.error_text = ft.Text(
            "",
            color=Config.COLORS["error"],
            size=14,
            visible=False,
        )
        self.success_text = ft.Text(
            "",
            color=Config.COLORS["success"],
            size=14,
            visible=False,
        )
        self.register_button = ft.ElevatedButton(
            "Зарегистрироваться",
            icon=ft.icons.PERSON_ADD,
            width=400,
            height=50,
            style=ft.ButtonStyle(
                color=ft.colors.WHITE,
                bgcolor=Config.COLORS["success"],
            ),
            on_click=self._on_register_click,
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
                scroll=ft.ScrollMode.AUTO,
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
                        "Регистрация",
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
        """Построение формы регистрации."""
        return ft.Container(
            content=ft.Column(
                controls=[
                    self.username_field,
                    self.password_field,
                    self.confirm_password_field,
                    self.full_name_field,
                    self.email_field,
                    self.role_dropdown,
                    self.class_number_field,
                    self.age_field,
                    self.favorite_subject_field,
                    self.error_text,
                    self.success_text,
                    self.register_button,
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
        """Построение футера с ссылкой на вход."""
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Text(
                        "Уже есть аккаунт? ",
                        size=16,
                        color=Config.COLORS["dark"],
                    ),
                    ft.TextButton(
                        "Войти",
                        on_click=lambda _: self.app.show_login_screen(),
                        style=ft.ButtonStyle(
                            color=Config.COLORS["primary"],
                        ),
                    ),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
            ),
        )
    
    def _on_role_change(self, e: ft.ControlEvent) -> None:
        """
        Обработчик изменения роли.
        
        Args:
            e: Событие изменения
        """
        role_str = self.role_dropdown.value
        is_student = role_str == UserRole.STUDENT.value
        
        # Показываем/скрываем поля для учеников
        self.class_number_field.visible = is_student
        self.age_field.visible = is_student
        self.favorite_subject_field.visible = is_student
        
        self.app.page.update()
    
    def _on_register_click(self, e: ft.ControlEvent) -> None:
        """
        Обработчик нажатия на кнопку регистрации.
        
        Args:
            e: Событие клика
        """
        username = self.username_field.value
        password = self.password_field.value
        confirm_password = self.confirm_password_field.value
        full_name = self.full_name_field.value or None
        email = self.email_field.value or None
        role_str = self.role_dropdown.value
        
        # Валидация
        if not username or not password or not confirm_password:
            self._show_error("Заполните обязательные поля")
            return
        
        if password != confirm_password:
            self._show_error("Пароли не совпадают")
            return
        
        if not role_str:
            self._show_error("Выберите роль")
            return
        
        try:
            role = UserRole(role_str)
            
            # Для учеников получаем дополнительные поля
            class_number = None
            age = None
            favorite_subject = None
            
            if role == UserRole.STUDENT:
                class_number_str = self.class_number_field.value
                age_str = self.age_field.value
                favorite_subject = self.favorite_subject_field.value or None
                
                if class_number_str:
                    try:
                        class_number = int(class_number_str)
                    except ValueError:
                        self._show_error("Класс должен быть числом")
                        return
                
                if age_str:
                    try:
                        age = int(age_str)
                        if age < 6 or age > 18:
                            self._show_error("Возраст должен быть от 6 до 18 лет")
                            return
                    except ValueError:
                        self._show_error("Возраст должен быть числом")
                        return
            
            user = self.auth_service.register(
                username=username,
                password=password,
                role=role,
                full_name=full_name,
                email=email,
                class_number=class_number,
                age=age,
                favorite_subject=favorite_subject
            )
            self._show_success("Регистрация успешна! Перенаправление...")
            self.app.page.update()
            # Переход после успешной регистрации
            self.app.set_current_user(user)
            self.app.show_main_screen(None)
        except ValidationError as ex:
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
        self.success_text.visible = False
        self.error_text.update()
        self.success_text.update()
    
    def _show_success(self, message: str) -> None:
        """
        Отображение успешного сообщения.
        
        Args:
            message: Текст сообщения
        """
        self.success_text.value = message
        self.success_text.visible = True
        self.error_text.visible = False
        self.success_text.update()
        self.error_text.update()


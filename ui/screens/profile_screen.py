"""
Экран профиля пользователя.
"""
import flet as ft
from typing import TYPE_CHECKING
from core.config import Config
from auth.models import User, UserRole
from auth.repository import UserRepository
from gamification.service import GamificationService

if TYPE_CHECKING:
    from ui.app import VSHEApp


class ProfileScreen:
    """Экран профиля пользователя."""
    
    def __init__(self, app: "VSHEApp", user: User):
        """
        Инициализация экрана.
        
        Args:
            app: Экземпляр главного приложения
            user: Текущий пользователь
        """
        self.app = app
        self.user = user
        self.gamification_service = GamificationService()
        self.user_repository = UserRepository()
        self.user_achievements = self.gamification_service.get_user_achievements(user.id)
        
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
                    self._build_content(),
                ],
                spacing=0,
                expand=True,
            ),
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
        role_names = {
            UserRole.STUDENT: "Ученик",
            UserRole.TEACHER: "Учитель",
            UserRole.PARENT: "Родитель",
            UserRole.ADMIN: "Администратор",
        }
        
        # Аватарка пользователя
        avatar_widget = None
        if self.user.avatar_path:
            try:
                avatar_widget = ft.Image(
                    src=self.user.avatar_path,
                    width=80,
                    height=80,
                    fit=ft.ImageFit.COVER,
                    border_radius=40,
                )
            except:
                avatar_widget = ft.Icon(ft.icons.PERSON, size=80, color=Config.COLORS["primary"])
        else:
            avatar_widget = ft.Icon(ft.icons.PERSON, size=80, color=Config.COLORS["primary"])
        
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.IconButton(
                        icon=ft.icons.ARROW_BACK,
                        on_click=lambda _: self.app.show_main_screen(self.app.current_expert),
                        tooltip="Назад",
                    ),
                    ft.Container(
                        content=avatar_widget,
                        on_click=self._on_avatar_click,
                        tooltip="Нажмите, чтобы изменить аватарку",
                        border=ft.border.all(2, Config.COLORS["primary"]),
                        border_radius=40,
                        padding=0,
                    ),
                    ft.Column(
                        controls=[
                            ft.Text(
                                self.user.full_name or self.user.username,
                                size=28,
                                weight=ft.FontWeight.BOLD,
                                color=Config.COLORS["dark"],
                            ),
                            ft.Text(
                                role_names.get(self.user.role, self.user.role.value),
                                size=16,
                                color=Config.COLORS["dark"],
                            ),
                        ],
                        spacing=5,
                    ),
                ],
                spacing=15,
                alignment=ft.MainAxisAlignment.START,
            ),
            padding=ft.padding.all(20),
            bgcolor=ft.colors.WHITE,
            border=ft.border.only(
                bottom=ft.BorderSide(1, Config.COLORS["light"])
            ),
        )
    
    def _build_content(self) -> ft.Container:
        """Построение основного содержимого."""
        controls_list = []
        
        # Для родителя и администратора показываем только информацию
        if self.user.role in [UserRole.PARENT, UserRole.ADMIN]:
            controls_list = [
                self._build_info_section(),
                self._build_actions_section(),
            ]
        # Для ученика показываем статистику, достижения, информацию и действия
        elif self.user.role == UserRole.STUDENT:
            controls_list = [
                self._build_stats_section(),
                self._build_achievements_section(),
                self._build_info_section(),
                self._build_actions_section(),
            ]
        # Для учителя показываем статистику, информацию и действия
        else:
            controls_list = [
                self._build_stats_section(),
                self._build_info_section(),
                self._build_actions_section(),
            ]
        
        return ft.Container(
            content=ft.Column(
                controls=controls_list,
                spacing=20,
                scroll=ft.ScrollMode.AUTO,
            ),
            padding=ft.padding.all(30),
            expand=True,
        )
    
    def _build_stats_section(self) -> ft.Container:
        """Построение секции статистики."""
        return ft.Container(
            content=ft.Row(
                controls=[
                    self._build_stat_card(
                        "LessonCoin",
                        str(self.user.lesson_coins),
                        ft.icons.MONETIZATION_ON,
                        Config.COLORS["success"]
                    ),
                    self._build_stat_card(
                        "Рейтинг",
                        str(self.user.rating_points),
                        ft.icons.STAR,
                        Config.COLORS["primary"]
                    ),
                ],
                spacing=20,
            ),
        )
    
    def _build_stat_card(self, title: str, value: str, icon: str, color: str) -> ft.Container:
        """
        Построение карточки статистики.
        
        Args:
            title: Заголовок
            value: Значение
            icon: Иконка
            color: Цвет
            
        Returns:
            Контейнер с карточкой
        """
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Icon(icon, size=40, color=color),
                    ft.Text(
                        title,
                        size=16,
                        color=Config.COLORS["dark"],
                    ),
                    ft.Text(
                        value,
                        size=32,
                        weight=ft.FontWeight.BOLD,
                        color=color,
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=10,
            ),
            padding=ft.padding.all(30),
            border_radius=15,
            bgcolor=ft.colors.WHITE,
            shadow=ft.BoxShadow(
                spread_radius=1,
                blur_radius=10,
                color=ft.colors.with_opacity(0.1, ft.colors.BLACK),
                offset=ft.Offset(0, 3),
            ),
            expand=True,
        )
    
    def _build_achievements_section(self) -> ft.Container:
        """Построение секции достижений."""
        if not self.user_achievements:
            return ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(
                            "Достижения",
                            size=20,
                            weight=ft.FontWeight.BOLD,
                            color=Config.COLORS["dark"],
                        ),
                        ft.Text(
                            "Пока нет достижений. Продолжай учиться!",
                            size=14,
                            color=Config.COLORS["dark"],
                            text_align=ft.TextAlign.CENTER,
                        ),
                    ],
                    spacing=15,
                ),
                padding=ft.padding.all(20),
                border_radius=15,
                bgcolor=ft.colors.WHITE,
                shadow=ft.BoxShadow(
                    spread_radius=1,
                    blur_radius=10,
                    color=ft.colors.with_opacity(0.1, ft.colors.BLACK),
                    offset=ft.Offset(0, 3),
                ),
            )
        
        # Создаем сетку достижений
        achievement_cards = []
        for user_achievement, achievement in self.user_achievements:
            achievement_cards.append(
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Text(
                                achievement.icon,
                                size=48,
                                text_align=ft.TextAlign.CENTER,
                            ),
                            ft.Text(
                                achievement.name,
                                size=14,
                                weight=ft.FontWeight.BOLD,
                                color=Config.COLORS["dark"],
                                text_align=ft.TextAlign.CENTER,
                            ),
                            ft.Text(
                                achievement.description,
                                size=12,
                                color=Config.COLORS["dark"],
                                text_align=ft.TextAlign.CENTER,
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=5,
                    ),
                    padding=ft.padding.all(15),
                    border_radius=10,
                    bgcolor=Config.COLORS["light"],
                    width=150,
                    height=180,
                )
            )
        
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(
                        f"Достижения ({len(self.user_achievements)})",
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        color=Config.COLORS["dark"],
                    ),
                    ft.Container(
                        content=ft.Row(
                            controls=achievement_cards,
                            spacing=15,
                            wrap=True,
                        ),
                        padding=ft.padding.all(20),
                        border_radius=15,
                        bgcolor=Config.COLORS["light"],
                    ),
                ],
                spacing=15,
            ),
        )
    
    def _build_info_section(self) -> ft.Container:
        """Построение секции информации."""
        info_items = [
            ("Имя пользователя", self.user.username, ft.icons.PERSON),
            ("Email", self.user.email or "Не указан", ft.icons.EMAIL),
            ("Дата регистрации", 
             self.user.created_at.strftime("%d.%m.%Y") if self.user.created_at else "Неизвестно",
             ft.icons.CALENDAR_TODAY),
        ]
        
        # Добавляем информацию для учеников
        if self.user.role == UserRole.STUDENT:
            if self.user.class_number:
                info_items.append(
                    ("Класс", str(self.user.class_number), ft.icons.SCHOOL)
                )
            if self.user.age:
                info_items.append(
                    ("Возраст", f"{self.user.age} лет", ft.icons.CAKE)
                )
            if self.user.favorite_subject:
                info_items.append(
                    ("Любимый предмет", self.user.favorite_subject, ft.icons.BOOK)
                )
        
        # Добавляем количество детей для родителя
        if self.user.role == UserRole.PARENT:
            from auth.repository import UserRepository
            user_repo = UserRepository()
            children_count = len(user_repo.get_students_by_parent(self.user.id))
            info_items.append(
                ("Количество детей", str(children_count), ft.icons.PEOPLE)
            )
        
        info_rows = []
        for label, value, icon in info_items:
            info_rows.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Icon(icon, color=Config.COLORS["primary"]),
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        label,
                                        size=12,
                                        color=Config.COLORS["dark"],
                                        weight=ft.FontWeight.W_400,
                                    ),
                                    ft.Text(
                                        value,
                                        size=16,
                                        color=Config.COLORS["dark"],
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                ],
                                spacing=5,
                                expand=True,
                            ),
                        ],
                        spacing=15,
                    ),
                    padding=ft.padding.all(15),
                    border_radius=10,
                    bgcolor=ft.colors.WHITE,
                )
            )
        
        # Кнопка редактирования для учеников
        edit_button = None
        if self.user.role == UserRole.STUDENT:
            edit_button = ft.ElevatedButton(
                content=ft.Row(
                    controls=[
                        ft.Icon(ft.icons.EDIT, color=ft.colors.WHITE),
                        ft.Text("Редактировать профиль", size=14, weight=ft.FontWeight.BOLD),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=10,
                ),
                style=ft.ButtonStyle(
                    color=ft.colors.WHITE,
                    bgcolor=Config.COLORS["primary"],
                    padding=ft.padding.all(12),
                ),
                on_click=self._on_edit_profile_click,
            )
        
        controls_list = [
            ft.Text(
                "Информация",
                size=20,
                weight=ft.FontWeight.BOLD,
                color=Config.COLORS["dark"],
            ),
            ft.Container(
                content=ft.Column(
                    controls=info_rows,
                    spacing=10,
                ),
                padding=ft.padding.all(20),
                border_radius=15,
                bgcolor=Config.COLORS["light"],
            ),
        ]
        
        if edit_button:
            controls_list.append(edit_button)
        
        return ft.Container(
            content=ft.Column(
                controls=controls_list,
                spacing=15,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        )
    
    def _build_actions_section(self) -> ft.Container:
        """Построение секции действий."""
        actions = []
        
        # Кнопка выхода
        actions.append(
            ft.ElevatedButton(
                content=ft.Row(
                    controls=[
                        ft.Icon(ft.icons.LOGOUT, color=ft.colors.WHITE),
                        ft.Text("Выйти из аккаунта", size=16, weight=ft.FontWeight.BOLD),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=10,
                ),
                style=ft.ButtonStyle(
                    color=ft.colors.WHITE,
                    bgcolor=Config.COLORS["error"],
                    padding=ft.padding.all(15),
                ),
                width=400,
                on_click=self._on_logout_click,
            )
        )
        
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(
                        "Действия",
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        color=Config.COLORS["dark"],
                    ),
                    ft.Container(
                        content=ft.Column(
                            controls=actions,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=15,
                        ),
                        padding=ft.padding.all(20),
                        border_radius=15,
                        bgcolor=ft.colors.WHITE,
                        shadow=ft.BoxShadow(
                            spread_radius=1,
                            blur_radius=10,
                            color=ft.colors.with_opacity(0.1, ft.colors.BLACK),
                            offset=ft.Offset(0, 3),
                        ),
                    ),
                ],
                spacing=15,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        )
    
    def _on_avatar_click(self, e: ft.ControlEvent) -> None:
        """
        Обработчик нажатия на аватарку.
        
        Args:
            e: Событие клика
        """
        def on_file_picked(e: ft.FilePickerResultEvent) -> None:
            """Обработчик выбора файла."""
            if e.files and len(e.files) > 0:
                file_path = e.files[0].path
                if file_path:
                    # Сохраняем путь к файлу
                    self.user.avatar_path = file_path
                    self.user_repository.update_user(self.user)
                    
                    # Обновляем текущего пользователя в приложении
                    self.app.set_current_user(self.user)
                    
                    # Обновляем экран
                    self.app.page.clean()
                    self.app.page.add(self.build())
                    self.app.page.update()
                    
                    # Показываем успешное сообщение
                    self.app.page.snack_bar = ft.SnackBar(
                        content=ft.Text("Аватарка успешно обновлена!"),
                        bgcolor=Config.COLORS["success"],
                    )
                    self.app.page.snack_bar.open = True
                    self.app.page.update()
        
        file_picker = ft.FilePicker(on_result=on_file_picked)
        self.app.page.overlay.append(file_picker)
        file_picker.pick_files(
            dialog_title="Выберите изображение для аватарки",
            allowed_extensions=["jpg", "jpeg", "png", "gif", "bmp"],
            file_type=ft.FilePickerFileType.IMAGE,
        )
        self.app.page.update()
    
    def _on_edit_profile_click(self, e: ft.ControlEvent) -> None:
        """
        Обработчик нажатия на кнопку редактирования профиля.
        
        Args:
            e: Событие клика
        """
        # Поля для редактирования
        class_number_field = ft.TextField(
            label="Класс",
            value=str(self.user.class_number) if self.user.class_number else "",
            keyboard_type=ft.KeyboardType.NUMBER,
            expand=True,
        )
        age_field = ft.TextField(
            label="Возраст",
            value=str(self.user.age) if self.user.age else "",
            keyboard_type=ft.KeyboardType.NUMBER,
            expand=True,
        )
        favorite_subject_field = ft.TextField(
            label="Любимый предмет",
            value=self.user.favorite_subject or "",
            expand=True,
        )
        
        def update_profile(e: ft.ControlEvent) -> None:
            """Обновление профиля."""
            try:
                # Обновляем класс
                class_number = None
                if class_number_field.value:
                    class_number = int(class_number_field.value)
                
                # Обновляем возраст
                age = None
                if age_field.value:
                    age = int(age_field.value)
                    if age < 6 or age > 18:
                        self.app.page.snack_bar = ft.SnackBar(
                            content=ft.Text("Возраст должен быть от 6 до 18 лет"),
                            bgcolor=Config.COLORS["error"],
                        )
                        self.app.page.snack_bar.open = True
                        self.app.page.update()
                        return
                
                # Обновляем любимый предмет
                favorite_subject = favorite_subject_field.value or None
                
                # Обновляем пользователя
                self.user.class_number = class_number
                self.user.age = age
                self.user.favorite_subject = favorite_subject
                
                # Сохраняем в БД
                self.user_repository.update_user(self.user)
                
                # Обновляем текущего пользователя в приложении
                self.app.set_current_user(self.user)
                
                # Обновляем экран
                self.app.page.clean()
                self.app.page.add(self.build())
                self.app.page.update()
                
                dialog.open = False
                self.app.page.update()
                
                # Показываем успешное сообщение
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text("Профиль успешно обновлен!"),
                    bgcolor=Config.COLORS["success"],
                )
                self.app.page.snack_bar.open = True
                self.app.page.update()
            except ValueError:
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text("Введите корректные числа"),
                    bgcolor=Config.COLORS["error"],
                )
                self.app.page.snack_bar.open = True
                self.app.page.update()
            except Exception as ex:
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text(f"Ошибка: {str(ex)}"),
                    bgcolor=Config.COLORS["error"],
                )
                self.app.page.snack_bar.open = True
                self.app.page.update()
        
        dialog = ft.AlertDialog(
            title=ft.Text("Редактировать профиль"),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        class_number_field,
                        age_field,
                        favorite_subject_field,
                    ],
                    spacing=15,
                    width=300,
                ),
                padding=ft.padding.all(20),
            ),
            actions=[
                ft.TextButton(
                    "Отмена",
                    on_click=lambda e: setattr(dialog, "open", False) or self.app.page.update()
                ),
                ft.TextButton("Сохранить", on_click=update_profile),
            ],
        )
        
        self.app.page.dialog = dialog
        dialog.open = True
        self.app.page.update()
    
    def _on_logout_click(self, e: ft.ControlEvent) -> None:
        """
        Обработчик нажатия на кнопку выхода.
        
        Args:
            e: Событие клика
        """
        self.app.logout()


"""
Экран для администрации.
"""
import flet as ft
from typing import TYPE_CHECKING, List
from core.config import Config
from auth.models import UserRole
from auth.repository import UserRepository
from gamification.repository import GamificationRepository
from gamification.models import Achievement, AchievementType
from experts.repository import ExpertRepository
from experts.models import Expert

if TYPE_CHECKING:
    from ui.app import VSHEApp


class AdminScreen:
    """Экран для администрации."""
    
    def __init__(self, app: "VSHEApp"):
        """
        Инициализация экрана.
        
        Args:
            app: Экземпляр главного приложения
        """
        self.app = app
        self.user_repo = UserRepository()
        self.gamification_repo = GamificationRepository()
        self.expert_repo = ExpertRepository()
        self.current_tab = "users"  # users, achievements, experts
        self.users = []
        self.achievements = []
        self.experts = []
        self._load_data()
    
    def _load_data(self) -> None:
        """Загрузка данных."""
        self.users = self.user_repo.get_all_users()
        self.achievements = self.gamification_repo.get_all_achievements()
        self.experts = self.expert_repo.get_all_experts()
    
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
                    self._build_tabs(),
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
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.IconButton(
                        icon=ft.icons.ARROW_BACK,
                        on_click=self._on_back_click,
                        tooltip="Назад",
                    ),
                    ft.Text(
                        "Панель администрации",
                        size=24,
                        weight=ft.FontWeight.BOLD,
                        color=Config.COLORS["dark"],
                    ),
                    ft.Container(expand=True),
                    ft.IconButton(
                        icon=ft.icons.PERSON,
                        on_click=lambda _: self.app.show_profile_screen(),
                        tooltip="Профиль",
                    ),
                    ft.ElevatedButton(
                        "Выход из панели",
                        icon=ft.icons.EXIT_TO_APP,
                        on_click=self._on_exit_panel,
                        style=ft.ButtonStyle(
                            color=ft.colors.WHITE,
                            bgcolor=Config.COLORS["error"],
                        ),
                    ),
                ],
                alignment=ft.MainAxisAlignment.START,
            ),
            padding=ft.padding.all(20),
            bgcolor=ft.colors.WHITE,
            border=ft.border.only(
                bottom=ft.BorderSide(1, Config.COLORS["light"])
            ),
        )
    
    def _build_tabs(self) -> ft.Container:
        """Построение вкладок."""
        return ft.Container(
            content=ft.Tabs(
                selected_index=0 if self.current_tab == "users" else (1 if self.current_tab == "achievements" else 2),
                tabs=[
                    ft.Tab(
                        text="Пользователи",
                        icon=ft.icons.PEOPLE,
                        content=ft.Container(),
                    ),
                    ft.Tab(
                        text="Достижения",
                        icon=ft.icons.EMOJI_EVENTS,
                        content=ft.Container(),
                    ),
                    ft.Tab(
                        text="Эксперты",
                        icon=ft.icons.SCHOOL,
                        content=ft.Container(),
                    ),
                ],
                on_change=self._on_tab_change,
            ),
            bgcolor=ft.colors.WHITE,
        )
    
    def _on_back_click(self, e: ft.ControlEvent) -> None:
        """Обработчик нажатия кнопки назад."""
        # Возвращаемся на главный экран
        if self.app.current_user and self.app.current_user.role == UserRole.ADMIN:
            self.app.show_main_screen(self.app.current_expert)
        else:
            self.app.show_welcome_screen()
    
    def _on_exit_panel(self, e: ft.ControlEvent) -> None:
        """Обработчик выхода из панели управления."""
        # Возвращаемся на главный экран
        if self.app.current_user and self.app.current_user.role == UserRole.ADMIN:
            self.app.show_main_screen(self.app.current_expert)
        else:
            self.app.show_welcome_screen()
    
    def _on_tab_change(self, e: ft.ControlEvent) -> None:
        """Обработчик смены вкладки."""
        tab_index = e.control.selected_index
        if tab_index == 0:
            self.current_tab = "users"
        elif tab_index == 1:
            self.current_tab = "achievements"
        else:
            self.current_tab = "experts"
        
        self._load_data()  # Перезагружаем данные при смене вкладки
        self.app.page.clean()
        self.app.page.add(self.build())
        self.app.page.update()
    
    def _build_content(self) -> ft.Container:
        """Построение содержимого в зависимости от выбранной вкладки."""
        if self.current_tab == "users":
            return self._build_users_content()
        elif self.current_tab == "achievements":
            return self._build_achievements_content()
        else:
            return self._build_experts_content()
    
    def _build_users_content(self) -> ft.Container:
        """Построение содержимого вкладки пользователей."""
        if not self.users:
            return ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Text(
                                    "Управление пользователями",
                                    size=20,
                                    weight=ft.FontWeight.BOLD,
                                    color=Config.COLORS["dark"],
                                ),
                                ft.ElevatedButton(
                                    "Создать пользователя",
                                    icon=ft.icons.ADD,
                                    on_click=self._on_create_user_click,
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                        ft.Container(
                            content=ft.Text(
                                "Пользователи не найдены",
                                size=16,
                                color=Config.COLORS["dark"],
                                text_align=ft.TextAlign.CENTER,
                            ),
                            padding=ft.padding.all(40),
                            alignment=ft.alignment.center,
                        ),
                    ],
                    spacing=15,
                ),
                padding=ft.padding.all(30),
                expand=True,
            )
        
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Text(
                                "Управление пользователями",
                                size=20,
                                weight=ft.FontWeight.BOLD,
                                color=Config.COLORS["dark"],
                            ),
                            ft.ElevatedButton(
                                "Создать пользователя",
                                icon=ft.icons.ADD,
                                on_click=self._on_create_user_click,
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.Container(
                        content=ft.DataTable(
                            columns=[
                                ft.DataColumn(ft.Text("ID")),
                                ft.DataColumn(ft.Text("Имя пользователя")),
                                ft.DataColumn(ft.Text("Полное имя")),
                                ft.DataColumn(ft.Text("Роль")),
                                ft.DataColumn(ft.Text("LessonCoin")),
                                ft.DataColumn(ft.Text("Рейтинг")),
                                ft.DataColumn(ft.Text("Действия")),
                            ],
                            rows=[
                                ft.DataRow(
                                    cells=[
                                        ft.DataCell(ft.Text(str(user.id))),
                                        ft.DataCell(ft.Text(user.username)),
                                        ft.DataCell(ft.Text(user.full_name or "-")),
                                        ft.DataCell(ft.Text(user.role.value)),
                                        ft.DataCell(ft.Text(str(user.lesson_coins))),
                                        ft.DataCell(ft.Text(str(user.rating_points))),
                                        ft.DataCell(
                                            ft.Row(
                                                controls=[
                                                    ft.IconButton(
                                                        icon=ft.icons.EDIT,
                                                        icon_size=16,
                                                        tooltip="Редактировать",
                                                        on_click=lambda e, u=user: self._on_edit_user(u),
                                                    ),
                                                    ft.IconButton(
                                                        icon=ft.icons.DELETE,
                                                        icon_size=16,
                                                        icon_color=Config.COLORS["error"],
                                                        tooltip="Удалить",
                                                        on_click=lambda e, u=user: self._on_delete_user(u),
                                                    ),
                                                ],
                                                spacing=5,
                                            )
                                        ),
                                    ]
                                )
                                for user in self.users
                            ],
                        ),
                        expand=True,
                        border=ft.border.all(1, Config.COLORS["light"]),
                        border_radius=10,
                    ),
                ],
                spacing=15,
                scroll=ft.ScrollMode.AUTO,
            ),
            padding=ft.padding.all(30),
            expand=True,
        )
    
    def _build_achievements_content(self) -> ft.Container:
        """Построение содержимого вкладки достижений."""
        if not self.achievements:
            return ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Text(
                                    "Управление достижениями",
                                    size=20,
                                    weight=ft.FontWeight.BOLD,
                                    color=Config.COLORS["dark"],
                                ),
                                ft.ElevatedButton(
                                    "Создать достижение",
                                    icon=ft.icons.ADD,
                                    on_click=self._on_create_achievement_click,
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                        ft.Container(
                            content=ft.Text(
                                "Достижения не найдены",
                                size=16,
                                color=Config.COLORS["dark"],
                                text_align=ft.TextAlign.CENTER,
                            ),
                            padding=ft.padding.all(40),
                            alignment=ft.alignment.center,
                        ),
                    ],
                    spacing=15,
                ),
                padding=ft.padding.all(30),
                expand=True,
            )
        
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Text(
                                "Управление достижениями",
                                size=20,
                                weight=ft.FontWeight.BOLD,
                                color=Config.COLORS["dark"],
                            ),
                            ft.ElevatedButton(
                                "Создать достижение",
                                icon=ft.icons.ADD,
                                on_click=self._on_create_achievement_click,
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Container(
                                    content=ft.Row(
                                        controls=[
                                            ft.Text(achievement.icon, size=24),
                                            ft.Column(
                                                controls=[
                                                    ft.Text(achievement.name, size=16, weight=ft.FontWeight.BOLD),
                                                    ft.Text(achievement.description, size=12),
                                                    ft.Text(f"Тип: {achievement.achievement_type.value} | Требование: {achievement.requirement_value} | Награда: {achievement.coins_reward} LC", size=10),
                                                ],
                                                spacing=5,
                                                expand=True,
                                            ),
                                            ft.IconButton(
                                                icon=ft.icons.EDIT,
                                                tooltip="Редактировать",
                                                on_click=lambda e, a=achievement: self._on_edit_achievement(a),
                                            ),
                                            ft.IconButton(
                                                icon=ft.icons.DELETE,
                                                icon_color=Config.COLORS["error"],
                                                tooltip="Удалить",
                                                on_click=lambda e, a=achievement: self._on_delete_achievement(a),
                                            ),
                                        ],
                                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                    ),
                                    padding=ft.padding.all(15),
                                    border_radius=10,
                                    bgcolor=Config.COLORS["light"],
                                    border=ft.border.all(1, Config.COLORS["primary"]),
                                )
                                for achievement in self.achievements
                            ],
                            spacing=10,
                        ),
                        expand=True,
                    ),
                ],
                spacing=15,
                scroll=ft.ScrollMode.AUTO,
            ),
            padding=ft.padding.all(30),
            expand=True,
        )
    
    def _build_experts_content(self) -> ft.Container:
        """Построение содержимого вкладки экспертов."""
        if not self.experts:
            return ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Text(
                                    "Управление экспертами",
                                    size=20,
                                    weight=ft.FontWeight.BOLD,
                                    color=Config.COLORS["dark"],
                                ),
                                ft.ElevatedButton(
                                    "Создать эксперта",
                                    icon=ft.icons.ADD,
                                    on_click=self._on_create_expert_click,
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                        ft.Container(
                            content=ft.Text(
                                "Эксперты не найдены",
                                size=16,
                                color=Config.COLORS["dark"],
                                text_align=ft.TextAlign.CENTER,
                            ),
                            padding=ft.padding.all(40),
                            alignment=ft.alignment.center,
                        ),
                    ],
                    spacing=15,
                ),
                padding=ft.padding.all(30),
                expand=True,
            )
        
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Text(
                                "Управление экспертами",
                                size=20,
                                weight=ft.FontWeight.BOLD,
                                color=Config.COLORS["dark"],
                            ),
                            ft.ElevatedButton(
                                "Создать эксперта",
                                icon=ft.icons.ADD,
                                on_click=self._on_create_expert_click,
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Container(
                                    content=ft.Row(
                                        controls=[
                                            ft.Text(expert.avatar_emoji, size=32),
                                            ft.Column(
                                                controls=[
                                                    ft.Text(expert.name, size=18, weight=ft.FontWeight.BOLD),
                                                    ft.Text(expert.description, size=14),
                                                    ft.Text(f"Специализация: {expert.specialty}", size=12),
                                                ],
                                                spacing=5,
                                                expand=True,
                                            ),
                                            ft.IconButton(
                                                icon=ft.icons.EDIT,
                                                tooltip="Редактировать",
                                                on_click=lambda e, ex=expert: self._on_edit_expert(ex),
                                            ),
                                            ft.IconButton(
                                                icon=ft.icons.DELETE,
                                                icon_color=Config.COLORS["error"],
                                                tooltip="Удалить",
                                                on_click=lambda e, ex=expert: self._on_delete_expert(ex),
                                            ),
                                        ],
                                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                    ),
                                    padding=ft.padding.all(15),
                                    border_radius=10,
                                    bgcolor=Config.COLORS["light"],
                                    border=ft.border.all(1, Config.COLORS["primary"]),
                                )
                                for expert in self.experts
                            ],
                            spacing=10,
                        ),
                        expand=True,
                    ),
                ],
                spacing=15,
                scroll=ft.ScrollMode.AUTO,
            ),
            padding=ft.padding.all(30),
            expand=True,
        )
    
    def _on_create_user_click(self, e: ft.ControlEvent) -> None:
        """Обработчик создания пользователя."""
        username_field = ft.TextField(label="Имя пользователя", expand=True)
        password_field = ft.TextField(label="Пароль", password=True, expand=True)
        full_name_field = ft.TextField(label="Полное имя", expand=True)
        email_field = ft.TextField(label="Email", expand=True)
        role_dropdown = ft.Dropdown(
            label="Роль",
            options=[
                ft.dropdown.Option(UserRole.STUDENT.value, "Ученик"),
                ft.dropdown.Option(UserRole.TEACHER.value, "Учитель"),
                ft.dropdown.Option(UserRole.PARENT.value, "Родитель"),
                ft.dropdown.Option(UserRole.ADMIN.value, "Администратор"),
            ],
            expand=True,
        )
        
        def create_user(e: ft.ControlEvent) -> None:
            if not username_field.value or not password_field.value or not role_dropdown.value:
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text("Заполните обязательные поля"),
                    bgcolor=Config.COLORS["error"],
                )
                self.app.page.snack_bar.open = True
                self.app.page.update()
                return
            
            try:
                from auth.service import AuthService
                auth_service = AuthService()
                user = auth_service.register(
                    username=username_field.value,
                    password=password_field.value,
                    role=UserRole(role_dropdown.value),
                    full_name=full_name_field.value or None,
                    email=email_field.value or None,
                )
                
                self._load_data()
                self.app.page.clean()
                self.app.page.add(self.build())
                self.app.page.update()
                
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text(f"Пользователь {user.username} создан"),
                    bgcolor=Config.COLORS["success"],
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
            
            dialog.open = False
            self.app.page.update()
        
        dialog = ft.AlertDialog(
            title=ft.Text("Создать пользователя"),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        username_field,
                        password_field,
                        full_name_field,
                        email_field,
                        role_dropdown,
                    ],
                    spacing=15,
                    width=400,
                ),
                padding=ft.padding.all(20),
            ),
            actions=[
                ft.TextButton("Отмена", on_click=lambda e: setattr(dialog, "open", False) or self.app.page.update()),
                ft.TextButton("Создать", on_click=create_user),
            ],
        )
        
        self.app.page.dialog = dialog
        dialog.open = True
        self.app.page.update()
    
    def _on_edit_user(self, user) -> None:
        """Редактирование пользователя."""
        # Упрощенная версия - только изменение LessonCoin и рейтинга
        coins_field = ft.TextField(label="LessonCoin", value=str(user.lesson_coins), expand=True)
        rating_field = ft.TextField(label="Рейтинг", value=str(user.rating_points), expand=True)
        
        def update_user(e: ft.ControlEvent) -> None:
            try:
                user.lesson_coins = int(coins_field.value)
                user.rating_points = int(rating_field.value)
                self.user_repo.update_user(user)
                
                self._load_data()
                self.app.page.clean()
                self.app.page.add(self.build())
                self.app.page.update()
                
                dialog.open = False
                self.app.page.update()
            except ValueError:
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text("Введите корректные числа"),
                    bgcolor=Config.COLORS["error"],
                )
                self.app.page.snack_bar.open = True
                self.app.page.update()
        
        dialog = ft.AlertDialog(
            title=ft.Text(f"Редактировать {user.username}"),
            content=ft.Container(
                content=ft.Column(
                    controls=[coins_field, rating_field],
                    spacing=15,
                    width=300,
                ),
                padding=ft.padding.all(20),
            ),
            actions=[
                ft.TextButton("Отмена", on_click=lambda e: setattr(dialog, "open", False) or self.app.page.update()),
                ft.TextButton("Сохранить", on_click=update_user),
            ],
        )
        
        self.app.page.dialog = dialog
        dialog.open = True
        self.app.page.update()
    
    def _on_delete_user(self, user) -> None:
        """Удаление пользователя."""
        # В реальном приложении нужно реализовать удаление
        self.app.page.snack_bar = ft.SnackBar(
            content=ft.Text("Удаление пользователей пока не реализовано"),
            bgcolor=Config.COLORS["error"],
        )
        self.app.page.snack_bar.open = True
        self.app.page.update()
    
    def _on_create_achievement_click(self, e: ft.ControlEvent) -> None:
        """Создание достижения."""
        name_field = ft.TextField(label="Название", expand=True)
        description_field = ft.TextField(label="Описание", multiline=True, min_lines=2, expand=True)
        icon_field = ft.TextField(label="Иконка (эмодзи)", value="🏆", expand=True)
        type_dropdown = ft.Dropdown(
            label="Тип",
            options=[ft.dropdown.Option(t.value, t.value) for t in AchievementType],
            expand=True,
        )
        requirement_field = ft.TextField(label="Требование", value="1", expand=True)
        coins_field = ft.TextField(label="Награда (LessonCoin)", value="15", expand=True)
        
        def create_achievement(e: ft.ControlEvent) -> None:
            if not all([name_field.value, description_field.value, type_dropdown.value, requirement_field.value, coins_field.value]):
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text("Заполните все поля"),
                    bgcolor=Config.COLORS["error"],
                )
                self.app.page.snack_bar.open = True
                self.app.page.update()
                return
            
            try:
                achievement = Achievement(
                    name=name_field.value,
                    description=description_field.value,
                    icon=icon_field.value or "🏆",
                    achievement_type=AchievementType(type_dropdown.value),
                    requirement_value=int(requirement_field.value),
                    coins_reward=int(coins_field.value),
                )
                
                self.gamification_repo.create_achievement(achievement)
                
                self._load_data()
                self.app.page.clean()
                self.app.page.add(self.build())
                self.app.page.update()
                
                dialog.open = False
                self.app.page.update()
            except Exception as ex:
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text(f"Ошибка: {str(ex)}"),
                    bgcolor=Config.COLORS["error"],
                )
                self.app.page.snack_bar.open = True
                self.app.page.update()
        
        dialog = ft.AlertDialog(
            title=ft.Text("Создать достижение"),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        name_field,
                        description_field,
                        icon_field,
                        type_dropdown,
                        requirement_field,
                        coins_field,
                    ],
                    spacing=15,
                    width=400,
                ),
                padding=ft.padding.all(20),
            ),
            actions=[
                ft.TextButton("Отмена", on_click=lambda e: setattr(dialog, "open", False) or self.app.page.update()),
                ft.TextButton("Создать", on_click=create_achievement),
            ],
        )
        
        self.app.page.dialog = dialog
        dialog.open = True
        self.app.page.update()
    
    def _on_edit_achievement(self, achievement) -> None:
        """Редактирование достижения."""
        # Упрощенная версия
        self.app.page.snack_bar = ft.SnackBar(
            content=ft.Text("Редактирование достижений пока не реализовано"),
            bgcolor=Config.COLORS["error"],
        )
        self.app.page.snack_bar.open = True
        self.app.page.update()
    
    def _on_delete_achievement(self, achievement) -> None:
        """Удаление достижения."""
        # В реальном приложении нужно реализовать удаление
        self.app.page.snack_bar = ft.SnackBar(
            content=ft.Text("Удаление достижений пока не реализовано"),
            bgcolor=Config.COLORS["error"],
        )
        self.app.page.snack_bar.open = True
        self.app.page.update()
    
    def _on_create_expert_click(self, e: ft.ControlEvent) -> None:
        """Создание эксперта."""
        id_field = ft.TextField(label="ID (латиница, без пробелов)", expand=True)
        name_field = ft.TextField(label="Имя", expand=True)
        description_field = ft.TextField(label="Описание", multiline=True, min_lines=2, expand=True)
        emoji_field = ft.TextField(label="Эмодзи", value="👤", expand=True)
        color_field = ft.TextField(label="Цвет (hex)", value="#4361EE", expand=True)
        specialty_field = ft.TextField(label="Специализация", expand=True)
        
        def create_expert(e: ft.ControlEvent) -> None:
            if not all([id_field.value, name_field.value, description_field.value, emoji_field.value, color_field.value, specialty_field.value]):
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text("Заполните все поля"),
                    bgcolor=Config.COLORS["error"],
                )
                self.app.page.snack_bar.open = True
                self.app.page.update()
                return
            
            try:
                expert = Expert(
                    id=id_field.value,
                    name=name_field.value,
                    description=description_field.value,
                    avatar_emoji=emoji_field.value,
                    color=color_field.value,
                    specialty=specialty_field.value,
                )
                
                self.expert_repo.create_expert(expert)
                
                self._load_data()
                self.app.page.clean()
                self.app.page.add(self.build())
                self.app.page.update()
                
                dialog.open = False
                self.app.page.update()
            except Exception as ex:
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text(f"Ошибка: {str(ex)}"),
                    bgcolor=Config.COLORS["error"],
                )
                self.app.page.snack_bar.open = True
                self.app.page.update()
        
        dialog = ft.AlertDialog(
            title=ft.Text("Создать эксперта"),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        id_field,
                        name_field,
                        description_field,
                        emoji_field,
                        color_field,
                        specialty_field,
                    ],
                    spacing=15,
                    width=400,
                ),
                padding=ft.padding.all(20),
            ),
            actions=[
                ft.TextButton("Отмена", on_click=lambda e: setattr(dialog, "open", False) or self.app.page.update()),
                ft.TextButton("Создать", on_click=create_expert),
            ],
        )
        
        self.app.page.dialog = dialog
        dialog.open = True
        self.app.page.update()
    
    def _on_edit_expert(self, expert) -> None:
        """Редактирование эксперта."""
        name_field = ft.TextField(label="Имя", value=expert.name, expand=True)
        description_field = ft.TextField(label="Описание", value=expert.description, multiline=True, min_lines=2, expand=True)
        emoji_field = ft.TextField(label="Эмодзи", value=expert.avatar_emoji, expand=True)
        color_field = ft.TextField(label="Цвет (hex)", value=expert.color, expand=True)
        specialty_field = ft.TextField(label="Специализация", value=expert.specialty, expand=True)
        
        def update_expert(e: ft.ControlEvent) -> None:
            try:
                expert.name = name_field.value
                expert.description = description_field.value
                expert.avatar_emoji = emoji_field.value
                expert.color = color_field.value
                expert.specialty = specialty_field.value
                
                self.expert_repo.update_expert(expert)
                
                self._load_data()
                self.app.page.clean()
                self.app.page.add(self.build())
                self.app.page.update()
                
                dialog.open = False
                self.app.page.update()
            except Exception as ex:
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text(f"Ошибка: {str(ex)}"),
                    bgcolor=Config.COLORS["error"],
                )
                self.app.page.snack_bar.open = True
                self.app.page.update()
        
        dialog = ft.AlertDialog(
            title=ft.Text(f"Редактировать {expert.name}"),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        name_field,
                        description_field,
                        emoji_field,
                        color_field,
                        specialty_field,
                    ],
                    spacing=15,
                    width=400,
                ),
                padding=ft.padding.all(20),
            ),
            actions=[
                ft.TextButton("Отмена", on_click=lambda e: setattr(dialog, "open", False) or self.app.page.update()),
                ft.TextButton("Сохранить", on_click=update_expert),
            ],
        )
        
        self.app.page.dialog = dialog
        dialog.open = True
        self.app.page.update()
    
    def _on_delete_expert(self, expert) -> None:
        """Удаление эксперта."""
        def confirm_delete(e: ft.ControlEvent) -> None:
            try:
                self.expert_repo.delete_expert(expert.id)
                
                self._load_data()
                self.app.page.clean()
                self.app.page.add(self.build())
                self.app.page.update()
                
                dialog.open = False
                self.app.page.update()
            except Exception as ex:
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text(f"Ошибка: {str(ex)}"),
                    bgcolor=Config.COLORS["error"],
                )
                self.app.page.snack_bar.open = True
                self.app.page.update()
        
        dialog = ft.AlertDialog(
            title=ft.Text("Удалить эксперта"),
            content=ft.Text(f"Вы уверены, что хотите удалить {expert.name}?"),
            actions=[
                ft.TextButton("Отмена", on_click=lambda e: setattr(dialog, "open", False) or self.app.page.update()),
                ft.TextButton("Удалить", on_click=confirm_delete, style=ft.ButtonStyle(color=Config.COLORS["error"])),
            ],
        )
        
        self.app.page.dialog = dialog
        dialog.open = True
        self.app.page.update()


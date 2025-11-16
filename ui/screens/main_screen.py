"""
Главный экран ученика.
"""
import flet as ft
from typing import TYPE_CHECKING, Optional
from core.config import Config
from auth.models import UserRole
from experts.models import DEFAULT_EXPERTS
from experts.repository import ExpertRepository

if TYPE_CHECKING:
    from ui.app import VSHEApp


class MainScreen:
    """Главный экран ученика."""
    
    def __init__(self, app: "VSHEApp", expert_id: Optional[str]):
        """
        Инициализация экрана.
        
        Args:
            app: Экземпляр главного приложения
            expert_id: ID выбранного эксперта (может быть None)
        """
        self.app = app
        self.expert_id = expert_id
        # Если expert_id не передан, используем текущего эксперта из приложения
        if not self.expert_id:
            self.expert_id = app.current_expert
        
        # Загружаем эксперта из базы данных
        expert_repo = ExpertRepository()
        if self.expert_id:
            self.expert = expert_repo.get_expert(self.expert_id)
            if not self.expert:
                # Если не найден в БД, ищем в дефолтных
                self.expert = next((e for e in DEFAULT_EXPERTS if e.id == self.expert_id), None)
        else:
            self.expert = None
    
    def _get_responsive_size(self, base_size: int, min_size: int = 10, max_size: int = 32) -> int:
        """
        Получение адаптивного размера на основе ширины экрана.
        
        Args:
            base_size: Базовый размер
            min_size: Минимальный размер
            max_size: Максимальный размер
            
        Returns:
            Адаптивный размер
        """
        if not self.app.page:
            return base_size
        
        page_width = self.app.page.width or 1200
        # Масштабируем размер на основе ширины экрана
        # Для маленьких экранов (< 600px) уменьшаем, для больших (> 1200px) увеличиваем
        if page_width < 600:
            scale = 0.75
        elif page_width < 900:
            scale = 0.85
        elif page_width > 1600:
            scale = 1.1
        else:
            scale = 1.0
        
        size = int(base_size * scale)
        return max(min_size, min(max_size, size))
        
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
        expert_name = self.expert.name if self.expert else "Эксперт"
        expert_emoji = self.expert.avatar_emoji if self.expert else "👤"
        
        emoji_size = self._get_responsive_size(32, 24, 40)
        title_size = self._get_responsive_size(24, 18, 28)
        subtitle_size = self._get_responsive_size(16, 12, 18)
        
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.IconButton(
                        icon=ft.icons.ARROW_BACK,
                        on_click=self._on_back_click,
                        tooltip="Вернуться к выбору эксперта",
                    ),
                    ft.Row(
                        controls=[
                            ft.Text(expert_emoji, size=emoji_size),
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        f"Привет! Я {expert_name}",
                                        size=title_size,
                                        weight=ft.FontWeight.BOLD,
                                        color=Config.COLORS["dark"],
                                    ),
                                    ft.Text(
                                        "Готов учиться вместе?",
                                        size=subtitle_size,
                                        color=Config.COLORS["dark"],
                                    ),
                                ],
                                spacing=0,
                            ),
                        ],
                        spacing=15,
                    ),
                    ft.Container(expand=True),  # Spacer
                    ft.IconButton(
                        icon=ft.icons.PERSON,
                        on_click=lambda _: self.app.show_profile_screen(),
                        tooltip="Профиль",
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
        
    def _build_content(self) -> ft.Container:
        """Построение основного содержимого."""
        controls = []
        
        # LessonCoin показываем только для учеников и учителей
        user_role = self.app.current_user.role if self.app.current_user else UserRole.STUDENT
        if user_role in [UserRole.STUDENT, UserRole.TEACHER]:
            controls.append(self._build_lesson_coin_widget())
        
        controls.extend([
            self._build_progress_section(),
            self._build_quick_actions(),
        ])
        
        return ft.Container(
            content=ft.Column(
                controls=controls,
                spacing=20,
                scroll=ft.ScrollMode.AUTO,
            ),
            padding=ft.padding.symmetric(horizontal=20, vertical=20),
            expand=True,
        )
        
    def _build_lesson_coin_widget(self) -> ft.Container:
        """Построение виджета баланса LessonCoin."""
        coins = self.app.current_user.lesson_coins if self.app.current_user else 100
        icon_size = self._get_responsive_size(32, 24, 40)
        title_size = self._get_responsive_size(18, 14, 22)
        coins_size = self._get_responsive_size(32, 24, 40)
        
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(ft.icons.MONETIZATION_ON, size=icon_size, color=Config.COLORS["success"]),
                    ft.Column(
                        controls=[
                            ft.Text(
                                "LessonCoin",
                                size=title_size,
                                weight=ft.FontWeight.BOLD,
                                color=Config.COLORS["dark"],
                            ),
                            ft.Text(
                                str(coins),
                                size=coins_size,
                                weight=ft.FontWeight.BOLD,
                                color=Config.COLORS["success"],
                            ),
                        ],
                        spacing=5,
                    ),
                ],
                spacing=15,
            ),
            padding=ft.padding.symmetric(horizontal=15, vertical=15),
            border_radius=15,
            bgcolor=ft.colors.WHITE,
            shadow=ft.BoxShadow(
                spread_radius=1,
                blur_radius=10,
                color=ft.colors.with_opacity(0.1, ft.colors.BLACK),
                offset=ft.Offset(0, 3),
            ),
        )
        
    def _build_progress_section(self) -> ft.Container:
        """Построение секции достижений."""
        # Достижения показываем только для учеников
        user_role = self.app.current_user.role if self.app.current_user else UserRole.STUDENT
        if user_role != UserRole.STUDENT:
            return ft.Container()  # Пустой контейнер для не-учеников
        
        from gamification.service import GamificationService
        gamification_service = GamificationService()
        user_achievements = gamification_service.get_user_achievements(self.app.current_user.id) if self.app.current_user else []
        
        if not user_achievements:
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
                            size=self._get_responsive_size(14, 12, 16),
                            color=Config.COLORS["dark"],
                            text_align=ft.TextAlign.CENTER,
                        ),
                    ],
                    spacing=10,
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
        
        title_size = self._get_responsive_size(20, 16, 24)
        icon_size = self._get_responsive_size(32, 24, 40)
        name_size = self._get_responsive_size(12, 10, 14)
        
        # Адаптивные размеры карточек достижений
        page_width = self.app.page.width if self.app.page else 1200
        if page_width < 600:
            card_width = 80
            card_height = 80
        elif page_width < 900:
            card_width = 90
            card_height = 90
        else:
            card_width = 100
            card_height = 100
        
        # Показываем последние 6 достижений
        recent_achievements = user_achievements[:6]
        achievement_cards = []
        for user_achievement, achievement in recent_achievements:
            achievement_cards.append(
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Text(
                                achievement.icon,
                                size=icon_size,
                                text_align=ft.TextAlign.CENTER,
                            ),
                            ft.Text(
                                achievement.name,
                                size=name_size,
                                weight=ft.FontWeight.BOLD,
                                color=Config.COLORS["dark"],
                                text_align=ft.TextAlign.CENTER,
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=5,
                    ),
                    padding=ft.padding.all(10),
                    border_radius=10,
                    bgcolor=Config.COLORS["light"],
                    width=card_width,
                    height=card_height,
                )
            )
        
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(
                        f"Достижения ({len(user_achievements)})",
                        size=title_size,
                        weight=ft.FontWeight.BOLD,
                        color=Config.COLORS["dark"],
                    ),
                    ft.Container(
                        content=ft.Row(
                            controls=achievement_cards,
                            spacing=10,
                            wrap=True,
                        ),
                        padding=ft.padding.all(10),
                        border_radius=10,
                        bgcolor=Config.COLORS["light"],
                    ),
                ],
                spacing=10,
            ),
            padding=ft.padding.symmetric(horizontal=15, vertical=15),
            border_radius=15,
            bgcolor=ft.colors.WHITE,
            shadow=ft.BoxShadow(
                spread_radius=1,
                blur_radius=10,
                color=ft.colors.with_opacity(0.1, ft.colors.BLACK),
                offset=ft.Offset(0, 3),
            ),
        )
        
    def _build_quick_actions(self) -> ft.Container:
        """Построение секции быстрых действий."""
        user_role = self.app.current_user.role if self.app.current_user else UserRole.STUDENT
        
        # Адаптивные размеры для кнопок на основе ширины и высоты экрана
        page_width = self.app.page.width if self.app.page else 1200
        page_height = self.app.page.height if self.app.page else 800
        
        # Определяем размеры кнопок на основе ширины экрана
        if page_width < 600:
            button_width = 110
            button_height = 85
            icon_size = 30
            text_size = 13
        elif page_width < 900:
            button_width = 130
            button_height = 95
            icon_size = 34
            text_size = 14
        else:
            button_width = 150
            button_height = 100
            icon_size = 40
            text_size = 16
        
        # Дополнительная оптимизация по высоте экрана
        if page_height < 600:
            button_height = max(70, button_height - 15)
            icon_size = max(28, icon_size - 4)
            text_size = max(12, text_size - 1)
        elif page_height > 1000:
            button_height = min(110, button_height + 5)
        
        title_size = self._get_responsive_size(20, 16, 24)
        
        buttons = []
        
        # Кнопка "Новый урок" - только для учеников
        if user_role == UserRole.STUDENT:
            buttons.append(
                ft.ElevatedButton(
                    content=ft.Column(
                        controls=[
                            ft.Icon(ft.icons.ADD_CIRCLE, size=icon_size),
                            ft.Text("Новый\nурок", size=text_size, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10,
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                    style=ft.ButtonStyle(
                        color=ft.colors.WHITE,
                        bgcolor=Config.COLORS["primary"],
                        padding=ft.padding.all(15),
                    ),
                    width=button_width,
                    height=button_height,
                    expand=False,
                    on_click=self._on_new_lesson_click,
                )
            )
        
        # Кнопка "Создать урок" - для учителя
        if user_role == UserRole.TEACHER:
            buttons.append(
                ft.ElevatedButton(
                    content=ft.Column(
                        controls=[
                            ft.Icon(ft.icons.ADD_CIRCLE, size=icon_size),
                            ft.Text("Создать\nурок", size=text_size, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10,
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                    style=ft.ButtonStyle(
                        color=ft.colors.WHITE,
                        bgcolor=Config.COLORS["primary"],
                        padding=ft.padding.all(15),
                    ),
                    width=button_width,
                    height=button_height,
                    expand=False,
                    on_click=self._on_teacher_create_lesson_click,
                )
            )
        
        # Кнопка "Панель управления" - для администратора и родителя
        if user_role == UserRole.ADMIN:
            buttons.append(
                ft.ElevatedButton(
                    content=ft.Column(
                        controls=[
                            ft.Icon(ft.icons.SETTINGS, size=icon_size),
                            ft.Text("Панель\nуправления", size=text_size, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10,
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                    style=ft.ButtonStyle(
                        color=ft.colors.WHITE,
                        bgcolor=Config.COLORS["primary"],
                        padding=ft.padding.all(15),
                    ),
                    width=button_width,
                    height=button_height,
                    expand=False,
                    on_click=self._on_admin_panel_click,
                )
            )
        
        # Кнопка "Панель управления" - для родителя
        if user_role == UserRole.PARENT:
            buttons.append(
                ft.ElevatedButton(
                    content=ft.Column(
                        controls=[
                            ft.Icon(ft.icons.SETTINGS, size=icon_size),
                            ft.Text("Панель\nуправления", size=text_size, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10,
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                    style=ft.ButtonStyle(
                        color=ft.colors.WHITE,
                        bgcolor=Config.COLORS["primary"],
                        padding=ft.padding.all(15),
                    ),
                    width=button_width,
                    height=button_height,
                    expand=False,
                    on_click=self._on_parent_panel_click,
                )
            )
        
        # Кнопка "Уроки от учителя" - только для учеников
        if user_role == UserRole.STUDENT:
            buttons.append(
                ft.ElevatedButton(
                    content=ft.Column(
                        controls=[
                            ft.Icon(ft.icons.SCHOOL, size=icon_size),
                            ft.Text("Уроки от\nучителя", size=text_size, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10,
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                    style=ft.ButtonStyle(
                        color=ft.colors.WHITE,
                        bgcolor=Config.COLORS["purple"],
                        padding=ft.padding.all(15),
                    ),
                    width=button_width,
                    height=button_height,
                    expand=False,
                    on_click=self._on_teacher_lessons_click,
                )
            )
        
        # Кнопка "История уроков" - только для учеников
        if user_role == UserRole.STUDENT:
            buttons.append(
                ft.ElevatedButton(
                    content=ft.Column(
                        controls=[
                            ft.Icon(ft.icons.HISTORY, size=icon_size),
                            ft.Text("История\nуроков", size=text_size, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10,
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                    style=ft.ButtonStyle(
                        color=Config.COLORS["dark"],
                        bgcolor=Config.COLORS["light"],
                        padding=ft.padding.all(15),
                    ),
                    width=button_width,
                    height=button_height,
                    expand=False,
                    on_click=self._on_history_click,
                )
            )
        
        # Кнопка "История уроков ребенка" - только для родителя (не для учителя/администратора)
        if user_role == UserRole.PARENT:
            buttons.append(
                ft.ElevatedButton(
                    content=ft.Column(
                        controls=[
                            ft.Icon(ft.icons.HISTORY, size=icon_size),
                            ft.Text("История\nуроков\nребенка", size=text_size, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10,
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                    style=ft.ButtonStyle(
                        color=Config.COLORS["dark"],
                        bgcolor=Config.COLORS["light"],
                        padding=ft.padding.all(15),
                    ),
                    width=button_width,
                    height=button_height,
                    expand=False,
                    on_click=self._on_child_history_click,
                )
            )
        
        # Кнопка "Рейтинг" - для всех
        buttons.append(
            ft.ElevatedButton(
                    content=ft.Column(
                        controls=[
                            ft.Icon(ft.icons.EMOJI_EVENTS, size=icon_size),
                            ft.Text("Рейтинг", size=text_size, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10,
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                style=ft.ButtonStyle(
                    color=ft.colors.WHITE,
                    bgcolor=Config.COLORS["secondary"],
                    padding=ft.padding.all(15),
                ),
                width=button_width,
                height=button_height,
                expand=False,
                on_click=self._on_leaderboard_click,
            )
        )
        
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(
                        "Быстрые действия",
                        size=title_size,
                        weight=ft.FontWeight.BOLD,
                        color=Config.COLORS["dark"],
                    ),
                    ft.Row(
                        controls=buttons,
                        spacing=15,
                        wrap=True,
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                ],
                spacing=15,
            ),
            padding=ft.padding.symmetric(horizontal=15, vertical=15),
            border_radius=15,
            bgcolor=ft.colors.WHITE,
            shadow=ft.BoxShadow(
                spread_radius=1,
                blur_radius=10,
                color=ft.colors.with_opacity(0.1, ft.colors.BLACK),
                offset=ft.Offset(0, 3),
            ),
        )
        
    def _on_new_lesson_click(self, e: ft.ControlEvent) -> None:
        """
        Обработчик нажатия на кнопку "Новый урок".
        
        Args:
            e: Событие клика
        """
        # Используем expert_id из экрана или из приложения
        expert_id = self.expert_id or self.app.current_expert
        
        if not expert_id:
            # Если эксперта нет, показываем экран выбора эксперта
            self.app.show_welcome_screen()
            return
        
        self.app.show_lesson_input_screen(expert_id)
        
    def _on_history_click(self, e: ft.ControlEvent) -> None:
        """
        Обработчик нажатия на кнопку "История уроков".
        
        Args:
            e: Событие клика
        """
        if not self.app.current_user:
            return
        
        from lessons.repository import LessonRepository
        lesson_repo = LessonRepository()
        lessons = lesson_repo.get_user_lessons(self.app.current_user.id)
        
        if not lessons:
            self.app.page.snack_bar = ft.SnackBar(
                content=ft.Text("У вас пока нет уроков"),
                bgcolor=Config.COLORS["error"],
            )
            self.app.page.snack_bar.open = True
            self.app.page.update()
            return
        
        # Создаем список уроков
        lesson_items = []
        for lesson in lessons:
            status_text = "Завершен" if lesson.status.value == "completed" else "В процессе"
            has_quiz = lesson.quiz is not None
            quiz_completed = lesson.quiz.is_completed() if lesson.quiz else False
            
            lesson_items.append(
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text(
                                        f"Урок от {lesson.expert_id}",
                                        size=16,
                                        weight=ft.FontWeight.BOLD,
                                        expand=True,
                                    ),
                                    ft.Text(
                                        status_text,
                                        size=12,
                                        color=Config.COLORS["success"] if lesson.status.value == "completed" else Config.COLORS["dark"],
                                    ),
                                ],
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            ),
                            ft.Text(
                                lesson.created_at.strftime("%d.%m.%Y %H:%M") if lesson.created_at else "Дата неизвестна",
                                size=12,
                                color=Config.COLORS["dark"],
                            ),
                            ft.Row(
                                controls=[
                                    ft.ElevatedButton(
                                        "Просмотр урока",
                                        icon=ft.icons.BOOK,
                                        on_click=lambda e, lid=lesson.id: self._on_view_lesson(lid),
                                        style=ft.ButtonStyle(
                                            color=ft.colors.WHITE,
                                            bgcolor=Config.COLORS["primary"],
                                        ),
                                    ),
                                    ft.ElevatedButton(
                                        "Просмотр викторины" if has_quiz and quiz_completed else "Викторина недоступна",
                                        icon=ft.icons.QUIZ,
                                        on_click=lambda e, lid=lesson.id, hq=has_quiz, qc=quiz_completed: self._on_view_quiz(lid, hq, qc),
                                        disabled=not has_quiz or not quiz_completed,
                                        style=ft.ButtonStyle(
                                            color=ft.colors.WHITE,
                                            bgcolor=Config.COLORS["secondary"] if has_quiz and quiz_completed else Config.COLORS["light"],
                                        ),
                                    ),
                                ],
                                spacing=10,
                            ),
                        ],
                        spacing=5,
                    ),
                    padding=ft.padding.all(15),
                    border_radius=10,
                    bgcolor=Config.COLORS["light"],
                    border=ft.border.all(1, Config.COLORS["primary"]),
                )
            )
        
        dialog = ft.AlertDialog(
            title=ft.Text("История уроков"),
            content=ft.Container(
                content=ft.Column(
                    controls=lesson_items,
                    spacing=10,
                    scroll=ft.ScrollMode.AUTO,
                ),
                padding=ft.padding.all(20),
                width=600,
                height=500,
            ),
            actions=[
                ft.TextButton("Закрыть", on_click=lambda e: setattr(dialog, "open", False) or self.app.page.update()),
            ],
        )
        
        self.app.page.dialog = dialog
        dialog.open = True
        self.app.page.update()
    
    def _on_view_lesson(self, lesson_id: int) -> None:
        """Просмотр урока."""
        self.app.page.dialog.open = False
        self.app.page.update()
        self.app.show_lesson_screen(lesson_id)
    
    def _on_view_quiz(self, lesson_id: int, has_quiz: bool, quiz_completed: bool) -> None:
        """Просмотр викторины (только просмотр ответов, без возможности изменения)."""
        if not has_quiz or not quiz_completed:
            return
        
        self.app.page.dialog.open = False
        self.app.page.update()
        # Показываем экран викторины в режиме просмотра
        self.app.show_quiz_screen(lesson_id)
    
    def _on_child_history_click(self, e: ft.ControlEvent) -> None:
        """
        Обработчик нажатия на кнопку "История уроков ребенка".
        
        Args:
            e: Событие клика
        """
        # Показываем историю уроков ребенка для родителя
        from auth.repository import UserRepository
        user_repo = UserRepository()
        children = user_repo.get_students_by_parent(self.app.current_user.id) if self.app.current_user else []
        
        if not children:
            self.app.page.snack_bar = ft.SnackBar(
                content=ft.Text("У вас нет прикрепленных детей"),
                bgcolor=Config.COLORS["error"],
            )
            self.app.page.snack_bar.open = True
            self.app.page.update()
            return
        
        # Если один ребенок, показываем его историю, иначе - выбор
        if len(children) == 1:
            # Показываем историю для единственного ребенка
            self._show_child_history(children[0])
        else:
            # Показываем выбор ребенка
            self._show_child_selection_dialog(children)
    
    def _show_child_selection_dialog(self, children) -> None:
        """Показать диалог выбора ребенка."""
        child_buttons = []
        for child in children:
            child_buttons.append(
                ft.ElevatedButton(
                    content=ft.Text(child.full_name or child.username, size=16),
                    on_click=lambda e, c=child: self._on_child_selected(c),
                    width=300,
                )
            )
        
        dialog = ft.AlertDialog(
            title=ft.Text("Выберите ребенка"),
            content=ft.Container(
                content=ft.Column(
                    controls=child_buttons,
                    spacing=10,
                ),
                padding=ft.padding.all(20),
                width=350,
            ),
            actions=[
                ft.TextButton("Отмена", on_click=lambda e: setattr(dialog, "open", False) or self.app.page.update()),
            ],
        )
        
        self.app.page.dialog = dialog
        dialog.open = True
        self.app.page.update()
    
    def _on_child_selected(self, child) -> None:
        """Обработчик выбора ребенка."""
        self.app.page.dialog.open = False
        self.app.page.update()
        self._show_child_history(child)
    
    def _show_child_history(self, child) -> None:
        """Показать историю уроков ребенка."""
        from lessons.repository import LessonRepository
        lesson_repo = LessonRepository()
        lessons = lesson_repo.get_user_lessons(child.id)
        
        # Создаем список уроков
        lesson_items = []
        for lesson in lessons:
            status_text = "Завершен" if lesson.status.value == "completed" else "В процессе"
            lesson_items.append(
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text(
                                        f"Урок от {lesson.expert_id}",
                                        size=16,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    ft.Text(status_text, size=12, color=Config.COLORS["success"] if lesson.status.value == "completed" else Config.COLORS["dark"]),
                                ],
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            ),
                            ft.Text(
                                lesson.created_at.strftime("%d.%m.%Y %H:%M") if lesson.created_at else "Дата неизвестна",
                                size=12,
                                color=Config.COLORS["dark"],
                            ),
                        ],
                        spacing=5,
                    ),
                    padding=ft.padding.all(10),
                    border_radius=5,
                    bgcolor=Config.COLORS["light"],
                )
            )
        
        dialog = ft.AlertDialog(
            title=ft.Text(f"История уроков: {child.full_name or child.username}"),
            content=ft.Container(
                content=ft.Column(
                    controls=lesson_items if lesson_items else [ft.Text("Нет уроков", size=14)],
                    spacing=10,
                ),
                padding=ft.padding.all(20),
                width=500,
                height=400,
            ),
            actions=[
                ft.TextButton("Закрыть", on_click=lambda e: setattr(dialog, "open", False) or self.app.page.update()),
            ],
        )
        
        self.app.page.dialog = dialog
        dialog.open = True
        self.app.page.update()
    
    def _on_admin_panel_click(self, e: ft.ControlEvent) -> None:
        """
        Обработчик нажатия на кнопку "Панель управления" для администратора.
        
        Args:
            e: Событие клика
        """
        self.app.show_admin_screen()
    
    def _on_parent_panel_click(self, e: ft.ControlEvent) -> None:
        """
        Обработчик нажатия на кнопку "Панель управления" для родителя.
        
        Args:
            e: Событие клика
        """
        self.app.show_parent_screen()
    
    def _on_teacher_lessons_click(self, e: ft.ControlEvent) -> None:
        """
        Обработчик нажатия на кнопку "Уроки от учителя".
        
        Args:
            e: Событие клика
        """
        self.app.show_teacher_lessons_screen()
    
    def _on_back_click(self, e: ft.ControlEvent) -> None:
        """Обработчик нажатия кнопки назад."""
        self.app.show_welcome_screen()
    
    def _on_teacher_create_lesson_click(self, e: ft.ControlEvent) -> None:
        """
        Обработчик нажатия на кнопку "Создать урок" для учителя.
        
        Args:
            e: Событие клика
        """
        # Переходим на экран учителя, где есть функционал создания урока
        self.app.show_teacher_screen()
    
    def _on_leaderboard_click(self, e: ft.ControlEvent) -> None:
        """
        Обработчик нажатия на кнопку "Рейтинг".
        
        Args:
            e: Событие клика
        """
        self.app.show_leaderboard_screen()


"""
Экран ввода урока (текст или фото).
"""
import flet as ft
from typing import TYPE_CHECKING, Optional
from core.config import Config
from lessons.service import LessonService
from auth.service import AuthService
from core.exceptions import APIError, ValidationError

if TYPE_CHECKING:
    from ui.app import VSHEApp


class LessonInputScreen:
    """Экран ввода урока."""
    
    def __init__(self, app: "VSHEApp", expert_id: Optional[str]):
        """
        Инициализация экрана.
        
        Args:
            app: Экземпляр главного приложения
            expert_id: ID выбранного эксперта (может быть None)
        """
        self.app = app
        self.expert_id = expert_id or app.current_expert
        # Загружаем эксперта из базы данных
        from experts.repository import ExpertRepository
        expert_repo = ExpertRepository()
        if self.expert_id:
            self.expert = expert_repo.get_expert(self.expert_id)
            if not self.expert:
                # Если не найден в БД, ищем в дефолтных
                from experts.models import DEFAULT_EXPERTS
                self.expert = next((e for e in DEFAULT_EXPERTS if e.id == self.expert_id), None)
        else:
            self.expert = None
        
        self.service = LessonService()
        self.auth_service = AuthService()
        self.input_field = ft.TextField(
            label="Введи тему урока или вопрос",
            multiline=True,
            min_lines=3,
            max_lines=10,
            hint_text="Например: Расскажи о планетах солнечной системы",
            expand=True,
        )
        self.submit_button = ft.ElevatedButton(
            "Создать урок",
            icon=ft.icons.CREATE,
            on_click=self._on_submit,
            style=ft.ButtonStyle(
                color=ft.colors.WHITE,
                bgcolor=Config.COLORS["primary"],
                padding=ft.padding.symmetric(horizontal=30, vertical=15),
            ),
        )
        self.progress_indicator = ft.ProgressRing(visible=False)
        self.error_text = ft.Text(
            "",
            color=Config.COLORS["error"],
            visible=False,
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
        
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.IconButton(
                        icon=ft.icons.ARROW_BACK,
                        on_click=lambda _: self.app.show_main_screen(self.expert_id),
                        tooltip="Назад",
                    ),
                    ft.Row(
                        controls=[
                            ft.Text(expert_emoji, size=32),
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        f"Новый урок с {expert_name}",
                                        size=24,
                                        weight=ft.FontWeight.BOLD,
                                        color=Config.COLORS["dark"],
                                    ),
                                ],
                                spacing=0,
                            ),
                        ],
                        spacing=15,
                    ),
                    ft.Container(expand=True),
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
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Text(
                                    "Что ты хочешь изучить?",
                                    size=20,
                                    weight=ft.FontWeight.BOLD,
                                    color=Config.COLORS["dark"],
                                ),
                                ft.Text(
                                    "Опиши тему урока или задай вопрос, и я создам для тебя интересный материал!",
                                    size=14,
                                    color=Config.COLORS["dark"],
                                ),
                                self.input_field,
                                ft.Row(
                                    controls=[
                                        self.submit_button,
                                        self.progress_indicator,
                                    ],
                                    spacing=15,
                                ),
                                self.error_text,
                            ],
                            spacing=15,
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
                    ),
                ],
                spacing=20,
                scroll=ft.ScrollMode.AUTO,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            ),
            padding=ft.padding.all(30),
            expand=True,
        )
    
    def _on_submit(self, e: ft.ControlEvent) -> None:
        """
        Обработчик отправки урока.
        
        Args:
            e: Событие клика
        """
        import threading
        
        input_text = self.input_field.value
        
        if not input_text or not input_text.strip():
            self._show_error("Пожалуйста, введи текст урока")
            return
        
        # Проверяем наличие expert_id
        if not self.expert_id:
            self._show_error("Пожалуйста, выбери эксперта перед созданием урока")
            # Перенаправляем на выбор эксперта
            self.app.show_welcome_screen()
            return
        
        # Показываем индикатор загрузки
        self.submit_button.disabled = True
        self.progress_indicator.visible = True
        self.error_text.visible = False
        self.app.page.update()
        
        def create_lesson_thread():
            import asyncio
            
            async def create_lesson_async():
                coins_deducted = False
                LESSON_COST = 15
                
                try:
                    # Проверяем баланс и списываем 15 LessonCoin за начало урока
                    try:
                        updated_user = self.auth_service.subtract_user_coins(
                            self.app.current_user.id,
                            LESSON_COST
                        )
                        # Обновляем текущего пользователя в приложении
                        self.app.set_current_user(updated_user)
                        coins_deducted = True
                    except ValidationError as coin_err:
                        self._show_error(str(coin_err))
                        return
                    
                    expert_name = self.expert.name if self.expert else "Эксперт"
                    expert_specialty = self.expert.specialty if self.expert else "Образование"
                    
                    # Создаем урок
                    lesson = await self.service.create_lesson(
                        user_id=self.app.current_user.id,
                        expert_id=self.expert_id,
                        expert_name=expert_name,
                        expert_specialty=expert_specialty,
                        input_text=input_text
                    )
                    
                    # Переходим на экран урока
                    self.app.show_lesson_screen(lesson.id)
                    
                except ValidationError as err:
                    # Возвращаем монеты, если они были списаны
                    if coins_deducted:
                        try:
                            refunded_user = self.auth_service.add_user_coins(
                                self.app.current_user.id,
                                LESSON_COST
                            )
                            self.app.set_current_user(refunded_user)
                        except Exception:
                            pass  # Игнорируем ошибки при возврате монет
                    self._show_error(str(err))
                except APIError as err:
                    # Возвращаем монеты, если они были списаны
                    if coins_deducted:
                        try:
                            refunded_user = self.auth_service.add_user_coins(
                                self.app.current_user.id,
                                LESSON_COST
                            )
                            self.app.set_current_user(refunded_user)
                        except Exception:
                            pass  # Игнорируем ошибки при возврате монет
                    
                    # Извлекаем понятное сообщение об ошибке
                    error_msg = str(err)
                    if "402" in error_msg or "Недостаточно средств" in error_msg:
                        error_msg = "Недостаточно средств на балансе DeepSeek API. Пожалуйста, обратитесь к администратору или пополните баланс API ключа."
                    elif "401" in error_msg:
                        error_msg = "Ошибка авторизации API. Проверьте настройки API ключа."
                    elif "429" in error_msg:
                        error_msg = "Превышен лимит запросов. Попробуйте позже."
                    
                    self._show_error(f"Ошибка при создании урока: {error_msg}")
                except Exception as err:
                    # Возвращаем монеты, если они были списаны
                    if coins_deducted:
                        try:
                            refunded_user = self.auth_service.add_user_coins(
                                self.app.current_user.id,
                                LESSON_COST
                            )
                            self.app.set_current_user(refunded_user)
                        except Exception:
                            pass  # Игнорируем ошибки при возврате монет
                    self._show_error(f"Неожиданная ошибка: {str(err)}")
                finally:
                    self._reset_submit_button()
            
            # Запускаем асинхронную функцию
            asyncio.run(create_lesson_async())
        
        # Запускаем в отдельном потоке
        thread = threading.Thread(target=create_lesson_thread, daemon=True)
        thread.start()
    
    def _reset_submit_button(self) -> None:
        """Сброс состояния кнопки отправки."""
        self.submit_button.disabled = False
        self.progress_indicator.visible = False
        self.app.page.update()
    
    def _show_error(self, message: str) -> None:
        """
        Показать сообщение об ошибке.
        
        Args:
            message: Текст ошибки
        """
        self.error_text.value = message
        self.error_text.visible = True
        self.app.page.update()


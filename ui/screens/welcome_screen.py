"""
Экран приветствия и выбора эксперта.
"""
import flet as ft
from typing import TYPE_CHECKING
from core.config import Config
from experts.models import DEFAULT_EXPERTS
from experts.repository import ExpertRepository

if TYPE_CHECKING:
    from ui.app import VSHEApp


class WelcomeScreen:
    """Экран приветствия с выбором эксперта."""
    
    def __init__(self, app: "VSHEApp"):
        """
        Инициализация экрана.
        
        Args:
            app: Экземпляр главного приложения
        """
        self.app = app
        # Загружаем экспертов из базы данных
        expert_repo = ExpertRepository()
        db_experts = expert_repo.get_all_experts()
        # Если в БД есть эксперты, используем их, иначе используем дефолтные
        self.experts = db_experts if db_experts else DEFAULT_EXPERTS
        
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
                    self._build_experts_grid(),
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
                        "Выбери своего виртуального эксперта",
                        size=24,
                        color=Config.COLORS["dark"],
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=10,
            ),
            padding=ft.padding.only(bottom=20),
        )
        
    def _build_experts_grid(self) -> ft.Container:
        """Построение сетки экспертов."""
        expert_cards = []
        
        for expert in self.experts:
            card = self._build_expert_card(expert)
            expert_cards.append(card)
            
        return ft.Container(
            content=ft.Row(
                controls=expert_cards,
                wrap=True,
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=20,
                run_spacing=20,
            ),
            width=self.app.page.width,
        )
        
    def _build_expert_card(self, expert) -> ft.Container:
        """
        Построение карточки эксперта.
        
        Args:
            expert: Модель эксперта
            
        Returns:
            Контейнер с карточкой эксперта
        """
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Container(
                        content=ft.Text(
                            expert.avatar_emoji,
                            size=64,
                        ),
                        width=120,
                        height=120,
                        border_radius=20,
                        bgcolor=expert.color + "20",
                        alignment=ft.alignment.center,
                        animate=ft.animation.Animation(300, ft.AnimationCurve.EASE_OUT),
                    ),
                    ft.Text(
                        expert.name,
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        color=Config.COLORS["dark"],
                    ),
                    ft.Text(
                        expert.description,
                        size=14,
                        color=Config.COLORS["dark"],
                        text_align=ft.TextAlign.CENTER,
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=10,
            ),
            width=200,
            padding=ft.padding.all(20),
            border_radius=20,
            bgcolor=ft.colors.WHITE,
            shadow=ft.BoxShadow(
                spread_radius=1,
                blur_radius=15,
                color=ft.colors.with_opacity(0.1, ft.colors.BLACK),
                offset=ft.Offset(0, 5),
            ),
            on_click=lambda e, expert_id=expert.id: self._on_expert_selected(expert_id),
            on_hover=lambda e: self._on_card_hover(e),
            animate=ft.animation.Animation(200, ft.AnimationCurve.EASE_OUT),
        )
        
    def _on_expert_selected(self, expert_id: str) -> None:
        """
        Обработчик выбора эксперта.
        
        Args:
            expert_id: ID выбранного эксперта
        """
        self.app.show_main_screen(expert_id)
        
    def _on_card_hover(self, e: ft.ControlEvent) -> None:
        """
        Обработчик наведения на карточку.
        
        Args:
            e: Событие наведения
        """
        if e.data == "true":
            e.control.scale = 1.05
            e.control.shadow = ft.BoxShadow(
                spread_radius=2,
                blur_radius=20,
                color=ft.colors.with_opacity(0.2, ft.colors.BLACK),
                offset=ft.Offset(0, 8),
            )
        else:
            e.control.scale = 1.0
            e.control.shadow = ft.BoxShadow(
                spread_radius=1,
                blur_radius=15,
                color=ft.colors.with_opacity(0.1, ft.colors.BLACK),
                offset=ft.Offset(0, 5),
            )
        e.control.update()


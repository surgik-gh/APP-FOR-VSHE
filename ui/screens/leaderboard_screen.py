"""
Экран рейтинга (таблица лидеров).
"""
import flet as ft
from typing import TYPE_CHECKING
from core.config import Config
from gamification.service import GamificationService

if TYPE_CHECKING:
    from ui.app import VSHEApp


class LeaderboardScreen:
    """Экран рейтинга."""
    
    def __init__(self, app: "VSHEApp"):
        """
        Инициализация экрана.
        
        Args:
            app: Экземпляр главного приложения
        """
        self.app = app
        self.gamification_service = GamificationService()
        self.leaderboard = self.gamification_service.get_leaderboard(limit=100)
        self.user_rank = None
        if self.app.current_user:
            self.user_rank = self.gamification_service.get_user_rank(self.app.current_user.id)
    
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
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.IconButton(
                        icon=ft.icons.ARROW_BACK,
                        on_click=lambda _: self.app.show_main_screen(self.app.current_expert),
                        tooltip="Назад",
                    ),
                    ft.Column(
                        controls=[
                            ft.Text(
                                "🏆 Таблица лидеров",
                                size=28,
                                weight=ft.FontWeight.BOLD,
                                color=Config.COLORS["dark"],
                            ),
                            *([ft.Text(
                                f"Твоя позиция: {self.user_rank}",
                                size=16,
                                color=Config.COLORS["dark"],
                            )] if self.user_rank is not None else []),
                        ],
                        spacing=5,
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
        if not self.leaderboard:
            return ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(
                            "Пока нет участников в рейтинге",
                            size=20,
                            color=Config.COLORS["dark"],
                            text_align=ft.TextAlign.CENTER,
                        ),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                padding=ft.padding.all(30),
                expand=True,
            )
        
        # Создаем строки таблицы
        rows = []
        medals = ["🥇", "🥈", "🥉"]
        
        for index, entry in enumerate(self.leaderboard, start=1):
            is_current_user = (
                self.app.current_user and 
                entry["id"] == self.app.current_user.id
            )
            
            # Определяем иконку места
            medal_icon = medals[index - 1] if index <= 3 else f"{index}."
            
            row_bgcolor = (
                Config.COLORS["primary"] if is_current_user 
                else ft.colors.WHITE
            )
            text_color = (
                ft.colors.WHITE if is_current_user 
                else Config.COLORS["dark"]
            )
            
            rows.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Text(
                                medal_icon,
                                size=24,
                                width=60,
                                text_align=ft.TextAlign.CENTER,
                            ),
                            ft.Container(
                                content=ft.Column(
                                    controls=[
                                        ft.Text(
                                            entry["full_name"] or entry["username"],
                                            size=18,
                                            weight=ft.FontWeight.BOLD,
                                            color=text_color,
                                        ),
                                        *([ft.Text(
                                            f"@{entry['username']}",
                                            size=14,
                                            color=text_color,
                                        )] if entry["full_name"] else []),
                                    ],
                                    spacing=5,
                                ),
                                expand=True,
                            ),
                            ft.Container(
                                content=ft.Row(
                                    controls=[
                                        ft.Icon(
                                            ft.icons.STAR,
                                            color="#FFD700" if index <= 3 else text_color,
                                            size=24,
                                        ),
                                        ft.Text(
                                            str(entry["rating_points"]),
                                            size=20,
                                            weight=ft.FontWeight.BOLD,
                                            color=text_color,
                                        ),
                                    ],
                                    spacing=10,
                                ),
                                width=150,
                            ),
                        ],
                        spacing=20,
                        alignment=ft.MainAxisAlignment.START,
                    ),
                    padding=ft.padding.all(15),
                    border_radius=10,
                    bgcolor=row_bgcolor,
                    shadow=ft.BoxShadow(
                        spread_radius=1,
                        blur_radius=5,
                        color=ft.colors.with_opacity(0.1, ft.colors.BLACK),
                        offset=ft.Offset(0, 2),
                    ) if is_current_user else ft.BoxShadow(
                        spread_radius=0,
                        blur_radius=0,
                        color=ft.colors.TRANSPARENT,
                        offset=ft.Offset(0, 0),
                    ),
                )
            )
        
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Container(
                        content=ft.Column(
                            controls=rows,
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
                    ),
                ],
                spacing=20,
                scroll=ft.ScrollMode.AUTO,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            ),
            padding=ft.padding.all(30),
            expand=True,
        )


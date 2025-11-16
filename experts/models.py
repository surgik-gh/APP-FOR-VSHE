"""
Модели виртуальных экспертов.
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class Expert:
    """Модель виртуального эксперта."""
    id: str
    name: str
    description: str
    avatar_emoji: str
    color: str
    specialty: str
    
    def __post_init__(self):
        """Валидация данных эксперта."""
        if not self.id or not self.name:
            raise ValueError("Expert must have id and name")


# Заглушки экспертов
DEFAULT_EXPERTS = [
    Expert(
        id="scientist",
        name="Ученый",
        description="Изучай науку и эксперименты",
        avatar_emoji="🔬",
        color="#4361EE",
        specialty="Наука"
    ),
    Expert(
        id="artist",
        name="Художник",
        description="Творчество и искусство",
        avatar_emoji="🎨",
        color="#F72585",
        specialty="Искусство"
    ),
    Expert(
        id="athlete",
        name="Спортсмен",
        description="Спорт и здоровый образ жизни",
        avatar_emoji="⚽",
        color="#38B000",
        specialty="Спорт"
    ),
    Expert(
        id="musician",
        name="Музыкант",
        description="Музыка и звуки",
        avatar_emoji="🎵",
        color="#7209B7",
        specialty="Музыка"
    ),
    Expert(
        id="historian",
        name="Историк",
        description="История и культура",
        avatar_emoji="📜",
        color="#3A0CA3",
        specialty="История"
    ),
    Expert(
        id="programmer",
        name="Программист",
        description="Технологии и программирование",
        avatar_emoji="💻",
        color="#4CC9F0",
        specialty="Технологии"
    ),
]


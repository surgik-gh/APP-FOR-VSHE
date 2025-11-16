"""
Клиент для работы с DeepSeek R1 API через OpenRouter.
"""
import json
import aiohttp
from typing import Optional, Dict, Any, List
from core.config import Config
from core.exceptions import APIError


class DeepSeekClient:
    """Клиент для взаимодействия с DeepSeek R1 API через OpenRouter."""
    
    def __init__(self, api_key: Optional[str] = None, api_url: Optional[str] = None):
        """
        Инициализация клиента.
        
        Args:
            api_key: API ключ DeepSeek
            api_url: URL API endpoint
        """
        self.api_key = api_key or Config.DEEPSEEK_API_KEY
        self.api_url = api_url or Config.DEEPSEEK_API_URL
        
        if not self.api_key:
            raise ValueError("DeepSeek API key is required. Set DEEPSEEK_API_KEY in .env file")
    
    async def _make_request(
        self,
        messages: List[Dict[str, str]],
        model: str = "deepseek/deepseek-r1",
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> Dict[str, Any]:
        """
        Выполнение запроса к API.
        
        Args:
            messages: Список сообщений для отправки
            model: Модель для использования
            temperature: Температура генерации
            max_tokens: Максимальное количество токенов
            
        Returns:
            Ответ от API
            
        Raises:
            APIError: При ошибке запроса
        """
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
            "HTTP-Referer": "https://github.com/vshe-app",
            "X-Title": "VSHE App"
        }
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.api_url,
                    headers=headers,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=60)
                ) as response:
                    if response.status != 200:
                        error_text = await response.text()
                        
                        # Пытаемся извлечь понятное сообщение об ошибке из JSON
                        error_message = error_text
                        try:
                            error_json = json.loads(error_text)
                            if isinstance(error_json, dict):
                                error_obj = error_json.get("error", {})
                                if isinstance(error_obj, dict):
                                    error_msg = error_obj.get("message") or error_obj.get("massage")  # Опечатка в API
                                    if error_msg:
                                        error_message = error_msg
                                    
                                    # Специальная обработка для ошибки недостатка средств
                                    if response.status == 402:
                                        error_message = "Недостаточно средств на балансе DeepSeek API. Пожалуйста, пополните баланс API ключа."
                                    elif response.status == 401:
                                        error_message = "Неверный API ключ DeepSeek. Проверьте настройки."
                                    elif response.status == 429:
                                        error_message = "Превышен лимит запросов к DeepSeek API. Попробуйте позже."
                        except (json.JSONDecodeError, AttributeError):
                            # Если не удалось распарсить JSON, используем исходный текст
                            pass
                        
                        raise APIError(
                            f"DeepSeek API error: {response.status} - {error_message}"
                        )
                    
                    data = await response.json()
                    return data
        except aiohttp.ClientError as e:
            raise APIError(f"Network error while calling DeepSeek API: {str(e)}")
        except json.JSONDecodeError as e:
            raise APIError(f"Invalid JSON response from DeepSeek API: {str(e)}")
    
    def _extract_content(self, response: Dict[str, Any]) -> str:
        """
        Извлечение текстового содержимого из ответа API.
        
        Args:
            response: Ответ от API
            
        Returns:
            Текстовое содержимое
        """
        try:
            choices = response.get("choices", [])
            if not choices:
                raise APIError("No choices in API response")
            
            message = choices[0].get("message", {})
            content = message.get("content", "")
            
            if not content:
                raise APIError("Empty content in API response")
            
            return content.strip()
        except (KeyError, IndexError) as e:
            raise APIError(f"Unexpected API response format: {str(e)}")
    
    async def generate_lesson_content(
        self,
        lesson_input: str,
        expert_name: str,
        expert_specialty: str
    ) -> str:
        """
        Генерация интересного материала по уроку.
        
        Args:
            lesson_input: Входной текст урока от пользователя
            expert_name: Имя эксперта
            expert_specialty: Специализация эксперта
            
        Returns:
            Сгенерированный материал урока
        """
        system_prompt = f"""Ты - виртуальный эксперт {expert_name}, специализирующийся на {expert_specialty}.
Твоя задача - создать интересный и увлекательный образовательный материал для детей от 6 лет на основе предоставленного урока.

Требования к материалу:
1. Материал должен быть понятным и интересным для детей
2. Используй простой язык, но не упрощай слишком сильно
3. Добавь интересные факты и примеры
4. Структурируй материал с заголовками и подзаголовками
5. Используй эмодзи для визуального оформления
6. Материал должен быть достаточно подробным (500-1000 слов)

Формат ответа: Markdown с заголовками, списками и эмодзи."""
        
        user_prompt = f"""Создай интересный материал по следующему уроку:

{lesson_input}

Сделай материал увлекательным и познавательным!"""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        response = await self._make_request(
            messages=messages,
            temperature=0.8,
            max_tokens=2000
        )
        
        return self._extract_content(response)
    
    async def generate_quiz(
        self,
        lesson_content: str,
        num_questions: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Генерация викторины по материалу урока.
        
        Args:
            lesson_content: Содержимое урока
            num_questions: Количество вопросов (5-15)
            
        Returns:
            Список вопросов викторины
        """
        if num_questions < 5:
            num_questions = 5
        elif num_questions > 15:
            num_questions = 15
        
        system_prompt = """Ты - создатель образовательных викторин для детей.
Твоя задача - создать вопросы на основе предоставленного материала.

Требования к вопросам:
1. Вопросы должны быть понятными для детей от 6 лет
2. Каждый вопрос должен иметь 4 варианта ответа
3. Только один вариант ответа правильный
4. Вопросы должны проверять понимание материала
5. Варианты ответов должны быть разнообразными

Формат ответа: JSON массив объектов, каждый объект имеет структуру:
{
  "question": "Текст вопроса",
  "options": ["Вариант 1", "Вариант 2", "Вариант 3", "Вариант 4"],
  "correct_answer": 0  // Индекс правильного ответа (0-3)
}

ВАЖНО: Верни ТОЛЬКО валидный JSON, без дополнительного текста."""
        
        user_prompt = f"""Создай {num_questions} вопросов викторины на основе следующего материала:

{lesson_content}

Верни ТОЛЬКО JSON массив с вопросами."""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        response = await self._make_request(
            messages=messages,
            temperature=0.7,
            max_tokens=2000
        )
        
        content = self._extract_content(response)
        
        # Очистка ответа от markdown форматирования, если есть
        content = content.strip()
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()
        
        try:
            quiz_data = json.loads(content)
            if not isinstance(quiz_data, list):
                raise ValueError("Quiz data must be a list")
            
            # Валидация структуры вопросов
            validated_quiz = []
            for i, item in enumerate(quiz_data):
                if not isinstance(item, dict):
                    continue
                
                question = item.get("question", "")
                options = item.get("options", [])
                correct_answer = item.get("correct_answer", 0)
                
                if not question or not options or len(options) != 4:
                    continue
                
                if not isinstance(correct_answer, int) or correct_answer < 0 or correct_answer > 3:
                    correct_answer = 0
                
                validated_quiz.append({
                    "question": question,
                    "options": options,
                    "correct_answer": correct_answer
                })
            
            if len(validated_quiz) < 5:
                raise APIError("Generated quiz has less than 5 valid questions")
            
            return validated_quiz[:num_questions]  # Ограничиваем до запрошенного количества
            
        except json.JSONDecodeError as e:
            raise APIError(f"Failed to parse quiz JSON: {str(e)}")
        except Exception as e:
            raise APIError(f"Error processing quiz: {str(e)}")


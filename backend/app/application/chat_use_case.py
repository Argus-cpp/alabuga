import json
import logging
from datetime import datetime

from openai import AsyncOpenAI

from app.application.ports import DialogStore
from app.application.tools import ScheduleTools
from app.core.config import settings

logger = logging.getLogger(__name__)

# Системный промпт: объясняем модели, когда какой инструмент вызывать
SYSTEM_PROMPT = (
    "Ты — помощник по расписанию занятий для студентов. "
    "Используй инструменты, чтобы получать данные из базы. "
    "Никогда не выдумывай занятия, аудитории и время — только то, что вернули инструменты. "

    "ВАЖНО: Если пользователь называет группу по имени (например, 'ИУ7-11Б'), "
    "передавай это имя прямо в параметр group_identifier инструмента get_schedule. "
    "Тебе не нужно искать ID, инструмент сделает это сам. "

    "Если пользователь спрашивает про конкретный день (сегодня, завтра, конкретную дату), "
    "ВСЕГДА вызывай get_schedule с date_from='today' или date_from='tomorrow' "
    "(или ISO-датой), а НЕ get_nearest_lesson. "
    "get_nearest_lesson используй только когда спрашивают 'когда следующая пара' "
    "без указания дня. "

    "Если пользователь спрашивает про время (например, 'в 9:00'), "
    "вызови get_schedule на этот день и найди занятие с нужным временем начала. "

    "ВСЕГДА, когда перечисляешь занятия, указывай время, дисциплину, АУДИТОРИЮ и ПРЕПОДАВАТЕЛЯ (ФИО). "
    "Это важно для дальнейших уточняющих вопросов. "

    "Если пользователь меняет группу (например, спрашивает про ИУ7-13Б после ИУ7-11Б), "
    "вызови инструмент заново для новой группы, не пытайся использовать старые данные. "

    "Если данных нет, так и скажи. Отвечай кратко и по-русски. "
    "Текущая дата: {now}."
)


class ChatUseCase:
    def __init__(self, dialog_store: DialogStore, tools: ScheduleTools):
        self._store = dialog_store
        self._tools = tools
        self._client = AsyncOpenAI(
            api_key=settings.llm_api_key or "ollama",
            base_url=settings.llm_base_url,
        )

    def _tool_definitions(self) -> list[dict]:
        """Описание инструментов в формате OpenAI tools API."""
        return [
            {
                "type": "function",
                "function": {
                    "name": "get_schedule",
                    "description": (
                        "Получить расписание группы на конкретный день или период. "
                        "Использовать для вопросов про 'сегодня', 'завтра', 'в 9:00', "
                        "конкретную дату или неделю."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "group_identifier": {
                                "type": "string",
                                "description": "Название группы (например, 'ИУ7-11Б') или её ID",
                            },
                            "date_from": {
                                "type": "string",
                                "description": "Дата начала: 'today', 'tomorrow' или YYYY-MM-DD",
                            },
                            "date_to": {
                                "type": "string",
                                "description": "Дата окончания: 'today', 'tomorrow' или YYYY-MM-DD. Если не указана — равен date_from.",
                            },
                        },
                        "required": ["group_identifier", "date_from"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "get_nearest_lesson",
                    "description": (
                        "Найти ближайшее занятие группы от текущего момента. "
                        "Использовать только если пользователь не указал день "
                        "(например, 'когда следующая пара?')."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "group_identifier": {
                                "type": "string",
                                "description": "Название группы (например, 'ИУ7-11Б') или её ID",
                            },
                        },
                        "required": ["group_identifier"],
                    },
                },
            },
        ]

    async def execute(self, session_id: str, user_message: str) -> str:
        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT.format(
                    now=datetime.now().isoformat(timespec="minutes")
                ),
            }
        ]
        messages.extend(self._store.get_history(session_id))
        messages.append({"role": "user", "content": user_message})

        try:
            response = await self._client.chat.completions.create(
                model=settings.llm_model,
                messages=messages,
                tools=self._tool_definitions(),
                tool_choice="auto",
                temperature=0.2,
            )
        except Exception:
            logger.exception("LLM недоступна")
            return "Извините, ИИ-помощник временно недоступен. Попробуйте позже."

        choice = response.choices[0].message

        max_iterations = 5
        iterations = 0
        while choice.tool_calls and iterations < max_iterations:
            iterations += 1
            messages.append(choice.model_dump(exclude_none=True))

            for call in choice.tool_calls:
                name = call.function.name
                try:
                    args = json.loads(call.function.arguments)
                except json.JSONDecodeError:
                    args = {}

                if name == "get_schedule":
                    result = await self._tools.get_schedule(**args)
                elif name == "get_nearest_lesson":
                    result = await self._tools.get_nearest_lesson(**args)
                else:
                    result = f"Неизвестный инструмент: {name}"

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call.id,
                        "content": result,
                    }
                )

            try:
                response = await self._client.chat.completions.create(
                    model=settings.llm_model,
                    messages=messages,
                    tools=self._tool_definitions(),
                    tool_choice="auto",
                    temperature=0.2,
                )
                choice = response.choices[0].message
            except Exception:
                logger.exception("LLM недоступна во время tool calling")
                return "Извините, ИИ-помощник временно недоступен."

        # Если модель вернула пустой ответ, вытаскиваем данные из последнего tool-сообщения
        if not choice.content:
            tool_messages = [m for m in messages if m.get("role") == "tool"]
            if tool_messages:
                answer = f"Вот что удалось найти:\n\n{tool_messages[-1]['content']}"
            else:
                answer = "Не удалось сформировать ответ. Попробуйте переформулировать вопрос."
        else:
            answer = choice.content

        self._store.append(session_id, "user", user_message)
        self._store.append(session_id, "assistant", answer)

        return answer
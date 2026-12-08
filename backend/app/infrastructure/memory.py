from collections import defaultdict

from app.application.ports import DialogStore


class InMemoryDialogStore(DialogStore):
    def __init__(self) -> None:
        self._history: dict[str, list[dict]] = defaultdict(list)

    def get_history(self, session_id: str) -> list[dict]:
        # возвращаем копию, чтобы caller не мог случайно изменить внутреннее состояние
        return list(self._history[session_id])

    def append(self, session_id: str, role: str, content: str) -> None:
        self._history[session_id].append({"role": role, "content": content})
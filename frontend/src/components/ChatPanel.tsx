import { useState } from "react";
import {
  Box,
  Button,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import { sendMessage } from "../api/chat";
import type { ChatMessage } from "../types";

const SESSION_ID = `session-${Math.random().toString(36).slice(2, 10)}`;

export function ChatPanel() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSend = async () => {
    if (!input.trim()) return;
    const question = input.trim();
    setInput("");
    setMessages((prev) => [...prev, { role: "user", content: question }]);
    setLoading(true);
    try {
      const { answer } = await sendMessage(SESSION_ID, question);
      setMessages((prev) => [...prev, { role: "assistant", content: answer }]);
    } catch (e) {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: `Ошибка: ${(e as Error).message}` },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box sx={{ height: "100%", display: "flex", flexDirection: "column", p: 2 }}>
      <Box sx={{ flex: 1, overflowY: "auto", mb: 2 }}>
        <Stack spacing={1}>
          {messages.length === 0 && (
            <Typography variant="body2" color="text.secondary" textAlign="center" mt={4}>
              Задайте вопрос о расписании
            </Typography>
          )}
          {messages.map((m, i) => (
            <Box
              key={i}
              sx={{
                alignSelf: m.role === "user" ? "flex-end" : "flex-start",
                bgcolor: m.role === "user" ? "primary.main" : "grey.100",
                color: m.role === "user" ? "primary.contrastText" : "text.primary",
                p: 1.5,
                borderRadius: 2,
                maxWidth: "85%",
                fontSize: 14,
              }}
            >
              {m.content}
            </Box>
          ))}
          {loading && <Typography variant="caption" color="text.secondary">Печатает…</Typography>}
        </Stack>
      </Box>
      <Stack direction="row" spacing={1}>
        <TextField
          fullWidth
          size="small"
          placeholder="Спросите про расписание…"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleSend()}
        />
        <Button variant="contained" onClick={handleSend} disabled={loading}>
          Отправить
        </Button>
      </Stack>
    </Box>
  );
}
import { useState } from "react";
import {
  Box,
  Button,
  Paper,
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
    <Paper sx={{ p: 2, height: "100%", display: "flex", flexDirection: "column" }}>
      <Typography variant="h6" gutterBottom>
        ИИ-помощник
      </Typography>
      <Box sx={{ flex: 1, overflowY: "auto", mb: 2 }}>
        <Stack spacing={1}>
          {messages.map((m, i) => (
            <Box
              key={i}
              sx={{
                alignSelf: m.role === "user" ? "flex-end" : "flex-start",
                bgcolor: m.role === "user" ? "primary.main" : "grey.200",
                color: m.role === "user" ? "primary.contrastText" : "text.primary",
                p: 1,
                borderRadius: 1,
                maxWidth: "85%",
              }}
            >
              {m.content}
            </Box>
          ))}
          {loading && <Typography variant="caption">Печатает…</Typography>}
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
    </Paper>
  );
}
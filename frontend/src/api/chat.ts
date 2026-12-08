import { request } from "./client";

export function sendMessage(
  sessionId: string,
  message: string
): Promise<{ answer: string }> {
  return request<{ answer: string }>("/chat", {
    method: "POST",
    body: JSON.stringify({ session_id: sessionId, message }),
  });
}
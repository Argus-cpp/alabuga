import { request } from "./client";
import type { Lesson, LessonCreate, ScheduleResponse } from "../types";

export function getSchedule(
  groupId: number | null, // <-- Теперь может быть null
  dateFrom: string,
  dateTo: string
): Promise<ScheduleResponse> {
  const params = new URLSearchParams({
    date_from: dateFrom,
    date_to: dateTo,
  });
  if (groupId !== null) {
    params.append("group_id", String(groupId));
  }
  return request<ScheduleResponse>(`/lessons?${params}`);
}

export function createLesson(payload: LessonCreate): Promise<Lesson> {
  return request<Lesson>("/lessons", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function updateLesson(id: number, payload: LessonCreate): Promise<Lesson> {
  return request<Lesson>(`/lessons/${id}`, {
    method: "PUT",
    body: JSON.stringify(payload),
  });
}

export function deleteLesson(id: number): Promise<void> {
  return request<void>(`/lessons/${id}`, { method: "DELETE" });
}
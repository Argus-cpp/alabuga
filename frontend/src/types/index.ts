export interface Lesson {
  id: number;
  group_id: number;
  discipline_id: number;
  teacher_id: number;
  date: string;         // YYYY-MM-DD
  start_time: string;   // HH:MM:SS
  end_time: string;
  room: string;
  discipline_name?: string | null;
  teacher_name?: string | null;
  group_name?: string | null;
}

export interface LessonCreate {
  group_id: number;
  discipline_id: number;
  teacher_id: number;
  date: string;
  start_time: string;
  end_time: string;
  room: string;
}

export interface ScheduleResponse {
  lessons: Lesson[];
}

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}
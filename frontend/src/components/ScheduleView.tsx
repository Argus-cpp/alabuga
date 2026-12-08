import { Alert, CircularProgress, Stack, Typography } from "@mui/material";
import { LessonCard } from "./LessonCard";
import type { Lesson } from "../types";

interface Props {
  lessons: Lesson[];
  loading: boolean;
  error: string | null;
  onEdit: (lesson: Lesson) => void;
  onDelete: (id: number) => void;
}

export function ScheduleView({ lessons, loading, error, onEdit, onDelete }: Props) {
  if (loading) return <CircularProgress />;
  if (error) return <Alert severity="error">{error}</Alert>;
  if (lessons.length === 0)
    return <Alert severity="info">На выбранную дату занятий нет</Alert>;

  return (
    <Stack spacing={2}>
      <Typography variant="h6">Занятия</Typography>
      {lessons.map((l) => (
        <LessonCard key={l.id} lesson={l} onEdit={onEdit} onDelete={onDelete} />
      ))}
    </Stack>
  );
}
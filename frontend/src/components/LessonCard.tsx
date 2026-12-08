import { Card, CardContent, IconButton, Stack, Typography } from "@mui/material";
import EditIcon from "@mui/icons-material/Edit";
import DeleteIcon from "@mui/icons-material/Delete";
import type { Lesson } from "../types";

interface Props {
  lesson: Lesson;
  onEdit: (lesson: Lesson) => void;
  onDelete: (id: number) => void;
}

export function LessonCard({ lesson, onEdit, onDelete }: Props) {
  return (
    <Card variant="outlined">
      <CardContent>
        <Stack direction="row" justifyContent="space-between" alignItems="flex-start">
          <div>
            <Typography variant="h6">
              {lesson.start_time.slice(0, 5)}–{lesson.end_time.slice(0, 5)}
            </Typography>
            <Typography variant="body1">
              {lesson.discipline_name ?? `Дисциплина #${lesson.discipline_id}`}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              {lesson.teacher_name ?? `Преподаватель #${lesson.teacher_id}`} · ауд. {lesson.room}
            </Typography>
          </div>
          <Stack direction="row">
            <IconButton onClick={() => onEdit(lesson)} size="small">
              <EditIcon />
            </IconButton>
            <IconButton onClick={() => onDelete(lesson.id)} size="small" color="error">
              <DeleteIcon />
            </IconButton>
          </Stack>
        </Stack>
      </CardContent>
    </Card>
  );
}
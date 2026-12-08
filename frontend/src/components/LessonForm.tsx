import { useState } from "react";
import {
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Stack,
  TextField,
} from "@mui/material";
import type { Lesson, LessonCreate } from "../types";

interface Props {
  open: boolean;
  initial: Lesson | null;
  groupId: number;
  date: string;
  onClose: () => void;
  onSubmit: (payload: LessonCreate) => Promise<void>;
}

export function LessonForm({ open, initial, groupId, date, onClose, onSubmit }: Props) {
  const [room, setRoom] = useState(initial?.room ?? "");
  const [disciplineId, setDisciplineId] = useState(initial?.discipline_id ?? 1);
  const [teacherId, setTeacherId] = useState(initial?.teacher_id ?? 1);
  const [start, setStart] = useState(initial?.start_time.slice(0, 5) ?? "09:00");
  const [end, setEnd] = useState(initial?.end_time.slice(0, 5) ?? "10:30");
  const [saving, setSaving] = useState(false);

  const handleSubmit = async () => {
    setSaving(true);
    try {
      await onSubmit({
        group_id: groupId,
        discipline_id: disciplineId,
        teacher_id: teacherId,
        date,
        start_time: start,
        end_time: end,
        room,
      });
      onClose();
    } finally {
      setSaving(false);
    }
  };

  return (
    <Dialog open={open} onClose={onClose} fullWidth maxWidth="sm">
      <DialogTitle>{initial ? "Редактировать занятие" : "Создать занятие"}</DialogTitle>
      <DialogContent>
        <Stack spacing={2} sx={{ mt: 1 }}>
          <TextField label="Аудитория" value={room} onChange={(e) => setRoom(e.target.value)} />
          <TextField
            label="ID дисциплины"
            type="number"
            value={disciplineId}
            onChange={(e) => setDisciplineId(Number(e.target.value))}
          />
          <TextField
            label="ID преподавателя"
            type="number"
            value={teacherId}
            onChange={(e) => setTeacherId(Number(e.target.value))}
          />
          <TextField
            label="Начало"
            type="time"
            value={start}
            onChange={(e) => setStart(e.target.value)}
            InputLabelProps={{ shrink: true }}
          />
          <TextField
            label="Конец"
            type="time"
            value={end}
            onChange={(e) => setEnd(e.target.value)}
            InputLabelProps={{ shrink: true }}
          />
        </Stack>
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Отмена</Button>
        <Button onClick={handleSubmit} disabled={saving} variant="contained">
          Сохранить
        </Button>
      </DialogActions>
    </Dialog>
  );
}
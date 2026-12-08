import { useCallback, useEffect, useState } from "react";
import {
  AppBar,
  Button,
  Container,
  Grid,
  Stack,
  Toolbar,
  Typography,
} from "@mui/material";
import { GroupSelector } from "./components/GroupSelector";
import { DateSelector } from "./components/DateSelector";
import { ScheduleView } from "./components/ScheduleView";
import { LessonForm } from "./components/LessonForm";
import { ChatPanel } from "./components/ChatPanel";
import { createLesson, deleteLesson, getSchedule, updateLesson } from "./api/lessons";
import type { Lesson, LessonCreate } from "./types";

function today(): string {
  return new Date().toISOString().slice(0, 10);
}

export default function App() {
  const [groupId, setGroupId] = useState(1);
  const [date, setDate] = useState(today());
  const [lessons, setLessons] = useState<Lesson[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [formOpen, setFormOpen] = useState(false);
  const [editing, setEditing] = useState<Lesson | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await getSchedule(groupId, date, date);
      setLessons(res.lessons);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  }, [groupId, date]);

  useEffect(() => {
    load();
  }, [load]);

  const handleSubmit = async (payload: LessonCreate) => {
    if (editing) {
      await updateLesson(editing.id, payload);
    } else {
      await createLesson(payload);
    }
    await load();
  };

  const handleDelete = async (id: number) => {
    if (!confirm("Удалить занятие?")) return;
    try {
      await deleteLesson(id);
      await load();
    } catch (e) {
      setError((e as Error).message);
    }
  };

  return (
    <>
      <AppBar position="static">
        <Toolbar>
          <Typography variant="h6" sx={{ flex: 1 }}>
            Расписание занятий
          </Typography>
        </Toolbar>
      </AppBar>
      <Container sx={{ mt: 3 }}>
        <Grid container spacing={3}>
          <Grid item xs={12} md={7}>
            <Stack direction="row" spacing={2} alignItems="center" mb={2}>
              <GroupSelector value={groupId} onChange={setGroupId} />
              <DateSelector value={date} onChange={setDate} />
              <Button
                variant="contained"
                onClick={() => {
                  setEditing(null);
                  setFormOpen(true);
                }}
              >
                Добавить
              </Button>
            </Stack>
            <ScheduleView
              lessons={lessons}
              loading={loading}
              error={error}
              onEdit={(l) => {
                setEditing(l);
                setFormOpen(true);
              }}
              onDelete={handleDelete}
            />
          </Grid>
          <Grid item xs={12} md={5}>
            <ChatPanel />
          </Grid>
        </Grid>
      </Container>
      <LessonForm
        key={`${editing?.id ?? "new"}-${formOpen}`}
        open={formOpen}
        initial={editing}
        groupId={groupId}
        date={date}
        onClose={() => setFormOpen(false)}
        onSubmit={handleSubmit}
      />
    </>
  );
}
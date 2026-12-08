import { useState } from "react";
import {
  Alert,
  Button,
  Dialog,
  DialogContent,
  DialogTitle,
  IconButton,
  List,
  ListItem,
  ListItemText,
  Stack,
  Tab,
  Tabs,
  TextField,
} from "@mui/material";
import DeleteIcon from "@mui/icons-material/Delete";
import {
  createDiscipline,
  createTeacher,
  deleteDiscipline,
  deleteTeacher,
} from "../api/catalog";
import type { Discipline, Teacher } from "../api/catalog";

interface Props {
  open: boolean;
  onClose: () => void;
  onUpdate: () => void;
  disciplines: Discipline[];
  teachers: Teacher[];
}

export function AdminPanel({
  open,
  onClose,
  onUpdate,
  disciplines,
  teachers,
}: Props) {
  const [tab, setTab] = useState(0);
  const [discName, setDiscName] = useState("");
  const [teacherName, setTeacherName] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleAddDiscipline = async () => {
    if (!discName.trim()) return;
    setLoading(true);
    setError(null);
    try {
      await createDiscipline(discName.trim());
      setDiscName("");
      onUpdate();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteDiscipline = async (id: number) => {
    if (!confirm("Удалить дисциплину?")) return;
    setLoading(true);
    setError(null);
    try {
      await deleteDiscipline(id);
      onUpdate();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  };

  const handleAddTeacher = async () => {
    if (!teacherName.trim()) return;
    setLoading(true);
    setError(null);
    try {
      await createTeacher(teacherName.trim());
      setTeacherName("");
      onUpdate();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteTeacher = async (id: number) => {
    if (!confirm("Удалить преподавателя?")) return;
    setLoading(true);
    setError(null);
    try {
      await deleteTeacher(id);
      onUpdate();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Dialog open={open} onClose={onClose} fullWidth maxWidth="md">
      <DialogTitle>Управление справочниками</DialogTitle>
      <DialogContent>
        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        <Tabs value={tab} onChange={(_, v) => setTab(v)} sx={{ mb: 2 }}>
          <Tab label="Дисциплины" />
          <Tab label="Преподаватели" />
        </Tabs>

        {tab === 0 && (
          <Stack spacing={2}>
            <Stack direction="row" spacing={2}>
              <TextField
                fullWidth
                size="small"
                label="Название дисциплины"
                value={discName}
                onChange={(e) => setDiscName(e.target.value)}
              />
              <Button
                variant="contained"
                onClick={handleAddDiscipline}
                disabled={loading}
              >
                Добавить
              </Button>
            </Stack>
            <List dense>
              {disciplines.map((d) => (
                <ListItem
                  key={d.id}
                  secondaryAction={
                    <IconButton
                      edge="end"
                      color="error"
                      onClick={() => handleDeleteDiscipline(d.id)}
                    >
                      <DeleteIcon />
                    </IconButton>
                  }
                >
                  <ListItemText primary={d.name} />
                </ListItem>
              ))}
              {disciplines.length === 0 && (
                <ListItem>
                  <ListItemText primary="Список пуст" />
                </ListItem>
              )}
            </List>
          </Stack>
        )}

        {tab === 1 && (
          <Stack spacing={2}>
            <Stack direction="row" spacing={2}>
              <TextField
                fullWidth
                size="small"
                label="ФИО преподавателя"
                value={teacherName}
                onChange={(e) => setTeacherName(e.target.value)}
              />
              <Button
                variant="contained"
                onClick={handleAddTeacher}
                disabled={loading}
              >
                Добавить
              </Button>
            </Stack>
            <List dense>
              {teachers.map((t) => (
                <ListItem
                  key={t.id}
                  secondaryAction={
                    <IconButton
                      edge="end"
                      color="error"
                      onClick={() => handleDeleteTeacher(t.id)}
                    >
                      <DeleteIcon />
                    </IconButton>
                  }
                >
                  <ListItemText primary={t.full_name} />
                </ListItem>
              ))}
              {teachers.length === 0 && (
                <ListItem>
                  <ListItemText primary="Список пуст" />
                </ListItem>
              )}
            </List>
          </Stack>
        )}
      </DialogContent>
    </Dialog>
  );
}
import { useCallback, useEffect, useState } from "react";
import {
  Box,
  Button,
  Container,
  Fab,
  Paper,
  Stack,
  Tab,
  Tabs,
  Typography,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  CircularProgress,
  Alert,
} from "@mui/material";
import ChatIcon from "@mui/icons-material/Chat";
import CloseIcon from "@mui/icons-material/Close";
import CalendarMonthIcon from "@mui/icons-material/CalendarMonth";
import AdminPanelIcon from "@mui/icons-material/AdminPanelSettings";
import LogoutIcon from "@mui/icons-material/Logout";
import { ScheduleView } from "./components/ScheduleView";
import { LessonForm } from "./components/LessonForm";
import { ChatPanel } from "./components/ChatPanel";
import { AdminPanel } from "./components/AdminPanel";
import { createLesson, deleteLesson, getSchedule, updateLesson } from "./api/lessons";
import { getDisciplines, getTeachers, Discipline, Teacher } from "./api/catalog";
import type { Lesson, LessonCreate } from "./types";

const GROUPS = [
  { id: 1, name: "ИУ7-11Б" },
  { id: 2, name: "ИУ7-12Б" },
  { id: 3, name: "ИУ7-13Б" },
];

function today(): string {
  return new Date().toISOString().slice(0, 10);
}

function getWeekRange() {
  const now = new Date();
  const day = now.getDay() || 7; // Пн = 1, Вс = 7
  const monday = new Date(now);
  monday.setDate(now.getDate() - day + 1);
  const sunday = new Date(monday);
  sunday.setDate(monday.getDate() + 6);
  return {
    start: monday.toISOString().slice(0, 10),
    end: sunday.toISOString().slice(0, 10),
  };
}

export default function App() {
  const [tab, setTab] = useState(0); // 0 = Один день, 1 = Неделя
  const [selectedGroupId, setSelectedGroupId] = useState<number | null>(null);
  const [date, setDate] = useState(today()); // Используется для добавления занятия

  const [lessons, setLessons] = useState<Lesson[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [formOpen, setFormOpen] = useState(false);
  const [editing, setEditing] = useState<Lesson | null>(null);
  const [chatOpen, setChatOpen] = useState(false);

  // Справочники и админ
  const [disciplines, setDisciplines] = useState<Discipline[]>([]);
  const [teachers, setTeachers] = useState<Teacher[]>([]);
  const [isAdmin, setIsAdmin] = useState(false);
  const [loginOpen, setLoginOpen] = useState(false);
  const [loginLoading, setLoginLoading] = useState(false);
  const [adminPanelOpen, setAdminPanelOpen] = useState(false);

  const loadCatalog = useCallback(async () => {
    try {
      const [d, t] = await Promise.all([getDisciplines(), getTeachers()]);
      setDisciplines(d);
      setTeachers(t);
    } catch (e) {
      console.error("Не удалось загрузить справочники", e);
    }
  }, []);

  const loadData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      if (tab === 0) {
        // Режим "Один день" — грузим всех на сегодня
        const res = await getSchedule(null, today(), today());
        setLessons(res.lessons);
      } else if (tab === 1 && selectedGroupId !== null) {
        // Режим "Неделя" — грузим одну группу на текущую неделю
        const { start, end } = getWeekRange();
        const res = await getSchedule(selectedGroupId, start, end);
        setLessons(res.lessons);
      } else {
        setLessons([]);
      }
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  }, [tab, selectedGroupId]);

  useEffect(() => { loadCatalog(); }, [loadCatalog]);
  useEffect(() => { loadData(); }, [loadData]);

  const handleLogin = () => {
    setLoginLoading(true);
    setTimeout(() => {
      setIsAdmin(true);
      setLoginOpen(false);
      setLoginLoading(false);
      loadCatalog();
    }, 1000);
  };

  const handleLogout = () => setIsAdmin(false);

  const handleSubmit = async (payload: LessonCreate) => {
    if (editing) await updateLesson(editing.id, payload);
    else await createLesson(payload);
    await loadData();
  };

  const handleDelete = async (id: number) => {
    if (!confirm("Удалить занятие?")) return;
    try {
      await deleteLesson(id);
      await loadData();
    } catch (e) {
      setError((e as Error).message);
    }
  };

  // Группировка занятий для режима "Один день"
  const groupedLessons = lessons.reduce((acc, lesson) => {
    const g = lesson.group_name || `Группа #${lesson.group_id}`;
    if (!acc[g]) acc[g] = [];
    acc[g].push(lesson);
    return acc;
  }, {} as Record<string, Lesson[]>);

  return (
    <Box sx={{ minHeight: "100vh", bgcolor: "#f0f4f8", py: 4 }}>
      <Container maxWidth="lg">
        <Paper elevation={0} sx={{ p: 3, borderRadius: 3 }}>

          {/* Шапка */}
          <Stack direction="row" alignItems="center" justifyContent="space-between" mb={3}>
            <Stack direction="row" alignItems="center" spacing={2}>
              <Box sx={{ bgcolor: "primary.main", borderRadius: 2, p: 1, display: "flex" }}>
                <CalendarMonthIcon sx={{ color: "white" }} />
              </Box>
              <Typography variant="h5" fontWeight="bold" color="primary">
                Экспресс-расписание
              </Typography>
            </Stack>

            {!isAdmin ? (
              <Button variant="outlined" startIcon={<AdminPanelIcon />} onClick={() => setLoginOpen(true)}>
                Войти как администратор
              </Button>
            ) : (
              <Stack direction="row" spacing={1}>
                <Button variant="contained" color="secondary" onClick={() => setAdminPanelOpen(true)}>
                  Справочники
                </Button>
                <Button variant="outlined" color="error" startIcon={<LogoutIcon />} onClick={handleLogout}>
                  Выйти
                </Button>
              </Stack>
            )}
          </Stack>

          {/* Вкладки */}
          <Tabs
            value={tab}
            onChange={(_, v) => { setTab(v); setSelectedGroupId(null); }}
            variant="fullWidth"
            sx={{
              bgcolor: "#e3eaf3",
              borderRadius: 2,
              mb: 3,
              "& .MuiTab-root": { textTransform: "none", fontWeight: 500 },
              "& .Mui-selected": { bgcolor: "white", borderRadius: 2 },
            }}
          >
            <Tab icon={<CalendarMonthIcon />} iconPosition="start" label="Один день" />
            <Tab icon={<CalendarMonthIcon />} iconPosition="start" label="Неделя" />
          </Tabs>

          {/* Контент: Один день */}
          {tab === 0 && (
            <Box>
              <Typography variant="h6" fontWeight="bold" color="primary" mb={2}>
                Расписание на сегодня ({today()})
              </Typography>

              {loading && <CircularProgress sx={{ display: "block", mx: "auto", my: 4 }} />}
              {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

              {!loading && !error && Object.keys(groupedLessons).length === 0 && (
                <Alert severity="info">На сегодня занятий нет</Alert>
              )}

              {!loading && !error && Object.entries(groupedLessons).map(([groupName, groupLessons]) => {
                const sorted = [...groupLessons].sort((a, b) => a.start_time.localeCompare(b.start_time));
                return (
                  <Box key={groupName} mb={4}>
                    <Typography variant="h6" color="secondary" mb={1}>
                      {groupName}
                    </Typography>
                    <ScheduleView
                      lessons={sorted}
                      loading={false}
                      error={null}
                      onEdit={(l) => { setEditing(l); setFormOpen(true); }}
                      onDelete={handleDelete}
                      isAdmin={isAdmin}
                      hideGroupColumn={true}
                    />
                  </Box>
                );
              })}

              {isAdmin && (
                <Button variant="contained" sx={{ mt: 2 }} onClick={() => { setEditing(null); setDate(today()); setFormOpen(true); }}>
                  Добавить занятие
                </Button>
              )}
            </Box>
          )}

          {/* Контент: Неделя */}
          {tab === 1 && (
            <Box>
              {selectedGroupId === null ? (
                // Выбор группы
                <TableContainer component={Paper} elevation={0} sx={{ border: "1px solid #e0e0e0" }}>
                  <Table size="small">
                    <TableHead sx={{ bgcolor: "#e3eaf3" }}>
                      <TableRow>
                        <TableCell sx={{ fontWeight: "bold", width: 80 }}>№ п.п</TableCell>
                        <TableCell sx={{ fontWeight: "bold" }}>Наименование группы</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {GROUPS.map((g, idx) => (
                        <TableRow key={g.id} hover onClick={() => setSelectedGroupId(g.id)} sx={{ cursor: "pointer" }}>
                          <TableCell>{idx + 1}</TableCell>
                          <TableCell sx={{ fontWeight: 500 }}>{g.name}</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              ) : (
                // Расписание на неделю по дням
                <Box>
                  <Stack direction="row" spacing={2} mb={3} alignItems="center">
                    <Button variant="outlined" onClick={() => setSelectedGroupId(null)}>← Назад к группам</Button>
                    {isAdmin && (
                      <Button variant="contained" onClick={() => { setEditing(null); setDate(today()); setFormOpen(true); }}>
                        Добавить занятие
                      </Button>
                    )}
                  </Stack>

                  <Typography variant="h6" fontWeight="bold" mb={3}>
                    Неделя {getWeekRange().start} — {getWeekRange().end}
                  </Typography>

                  {loading && <CircularProgress />}
                  {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

                  {/* Группируем занятия по дате */}
                  {!loading && !error && (() => {
                    const byDate = lessons.reduce((acc, lesson) => {
                      if (!acc[lesson.date]) acc[lesson.date] = [];
                      acc[lesson.date].push(lesson);
                      return acc;
                    }, {} as Record<string, Lesson[]>);

                    // Сортируем даты
                    const sortedDates = Object.keys(byDate).sort();

                    if (sortedDates.length === 0) {
                      return <Alert severity="info">На эту неделю занятий нет</Alert>;
                    }

                    return sortedDates.map((dateStr) => {
                      // Форматируем дату: "2026-12-09" -> "09.12.2026 Ср"
                      const d = new Date(dateStr);
                      const formattedDate = d.toLocaleDateString("ru-RU", {
                        day: "2-digit", month: "2-digit", year: "numeric",
                      });
                      const dayName = d.toLocaleDateString("ru-RU", { weekday: "short" });

                      return (
                        <Box key={dateStr} mb={4}>
                          <Typography variant="h6" color="secondary" mb={1}>
                            {formattedDate} ({dayName})
                          </Typography>
                          <ScheduleView
                            lessons={byDate[dateStr]}
                            loading={false}
                            error={null}
                            onEdit={(l) => { setEditing(l); setFormOpen(true); }}
                            onDelete={handleDelete}
                            isAdmin={isAdmin}
                            hideGroupColumn={true}
                          />
                        </Box>
                      );
                    });
                  })()}
                </Box>
              )}
            </Box>
          )}

        </Paper>
      </Container>

      {/* Модалка входа */}
      <Dialog open={loginOpen} onClose={() => !loginLoading && setLoginOpen(false)}>
        <DialogTitle>Вход в панель администратора</DialogTitle>
        <DialogContent>
          <Typography variant="body2" color="text.secondary" mb={2}>
            Демонстрационный режим. Пароль не требуется.
          </Typography>
          <TextField label="Логин" defaultValue="admin" disabled fullWidth />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setLoginOpen(false)} disabled={loginLoading}>Отмена</Button>
          <Button onClick={handleLogin} variant="contained" disabled={loginLoading}>
            {loginLoading ? <CircularProgress size={24} /> : "Войти"}
          </Button>
        </DialogActions>
      </Dialog>

      {/* Панель справочников */}
      <AdminPanel
        open={adminPanelOpen}
        onClose={() => setAdminPanelOpen(false)}
        onUpdate={loadCatalog}
        disciplines={disciplines}
        teachers={teachers}
      />

      {/* Модалка занятия */}
      <LessonForm
        key={`${editing?.id ?? "new"}-${formOpen}`}
        open={formOpen}
        initial={editing}
        groupId={selectedGroupId || 1}
        date={date}
        disciplines={disciplines}
        teachers={teachers}
        onClose={() => setFormOpen(false)}
        onSubmit={handleSubmit}
      />

      {/* Чат */}
      <Fab
        color="primary"
        aria-label="chat"
        onClick={() => setChatOpen((v) => !v)}
        sx={{ position: "fixed", bottom: 24, right: 24, zIndex: 1300 }}
      >
        {chatOpen ? <CloseIcon /> : <ChatIcon />}
      </Fab>
      {chatOpen && (
        <Paper
          elevation={8}
          sx={{
            position: "fixed",
            bottom: 90,
            right: 24,
            width: 380,
            height: 500,
            zIndex: 1300,
            display: "flex",
            flexDirection: "column",
            overflow: "hidden",
            borderRadius: 3,
          }}
        >
          <Box sx={{ bgcolor: "primary.main", color: "white", p: 2 }}>
            <Typography variant="subtitle1" fontWeight="bold">ИИ-помощник</Typography>
          </Box>
          <Box sx={{ flex: 1, overflow: "hidden" }}>
            <ChatPanel />
          </Box>
        </Paper>
      )}
    </Box>
  );
}

import {
  Alert, CircularProgress, Table, TableBody, TableCell, TableContainer,
  TableHead, TableRow, Paper, IconButton, Typography,
} from "@mui/material";
import EditIcon from "@mui/icons-material/Edit";
import DeleteIcon from "@mui/icons-material/Delete";
import type { Lesson } from "../types";

interface Props {
  lessons: Lesson[];
  loading: boolean;
  error: string | null;
  onEdit: (lesson: Lesson) => void;
  onDelete: (id: number) => void;
  isAdmin: boolean;
  hideGroupColumn?: boolean; // <-- Новый проп
}

export function ScheduleView({
  lessons, loading, error, onEdit, onDelete, isAdmin, hideGroupColumn = false
}: Props) {
  if (loading) return <CircularProgress sx={{ display: "block", mx: "auto", my: 4 }} />;
  if (error) return <Alert severity="error">{error}</Alert>;
  if (lessons.length === 0) return <Alert severity="info">На выбранную дату занятий нет</Alert>;

  return (
    <TableContainer component={Paper} elevation={0} sx={{ border: "1px solid #e0e0e0" }}>
      <Table size="small">
        <TableHead sx={{ bgcolor: "#e3eaf3" }}>
          <TableRow>
            {!hideGroupColumn && (
              <TableCell sx={{ fontWeight: "bold", width: 100 }}>Группа</TableCell>
            )}
            <TableCell sx={{ fontWeight: "bold", width: 80 }}>Пара</TableCell>
            <TableCell sx={{ fontWeight: "bold" }}>Предмет / Преподаватель</TableCell>
            {isAdmin && (
              <TableCell align="right" sx={{ fontWeight: "bold" }}>Действия</TableCell>
            )}
          </TableRow>
        </TableHead>
        <TableBody>
          {lessons.map((l, index) => (
            <TableRow key={l.id} sx={{ "&:nth-of-type(odd)": { bgcolor: "#f9fbfd" } }}>
              {!hideGroupColumn && (
                <TableCell>{l.group_name ?? `Группа #${l.group_id}`}</TableCell>
              )}
              <TableCell>{index + 1}</TableCell>
              <TableCell>
                <Typography variant="body2" fontWeight="bold">
                  {l.discipline_name ?? "Дисциплина"} ({l.room})
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  {l.teacher_name ?? "Преподаватель"}
                </Typography>
              </TableCell>
              {isAdmin && (
                <TableCell align="right">
                  <IconButton size="small" onClick={() => onEdit(l)}>
                    <EditIcon fontSize="small" />
                  </IconButton>
                  <IconButton size="small" color="error" onClick={() => onDelete(l.id)}>
                    <DeleteIcon fontSize="small" />
                  </IconButton>
                </TableCell>
              )}
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  );
}
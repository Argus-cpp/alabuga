import { MenuItem, TextField } from "@mui/material";

interface Props {
  value: number;
  onChange: (value: number) => void;
}

const GROUPS = [
  { id: 1, name: "ИУ7-11Б" },
  { id: 2, name: "ИУ7-12Б" },
  { id: 3, name: "ИУ7-13Б" },
];

export function GroupSelector({ value, onChange }: Props) {
  return (
    <TextField
      select
      label="Группа"
      value={value}
      onChange={(e) => onChange(Number(e.target.value))}
      size="small"
      sx={{ minWidth: 160 }}
    >
      {GROUPS.map((g) => (
        <MenuItem key={g.id} value={g.id}>
          {g.name}
        </MenuItem>
      ))}
    </TextField>
  );
}
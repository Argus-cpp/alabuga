import { TextField } from "@mui/material";

interface Props {
  value: string;
  onChange: (value: string) => void;
}

export function DateSelector({ value, onChange }: Props) {
  return (
    <TextField
      type="date"
      label="Дата"
      value={value}
      onChange={(e) => onChange(e.target.value)}
      size="small"
      InputLabelProps={{ shrink: true }}
    />
  );
}
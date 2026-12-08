import { request } from "./client";

export interface Discipline { id: number; name: string; }
export interface Teacher { id: number; full_name: string; }

export function getDisciplines(): Promise<Discipline[]> {
  return request<Discipline[]>("/catalog/disciplines");
}

export function createDiscipline(name: string): Promise<Discipline> {
  return request<Discipline>("/catalog/disciplines", {
    method: "POST",
    body: JSON.stringify({ name }),
  });
}

export function getTeachers(): Promise<Teacher[]> {
  return request<Teacher[]>("/catalog/teachers");
}

export function createTeacher(full_name: string): Promise<Teacher> {
  return request<Teacher>("/catalog/teachers", {
    method: "POST",
    body: JSON.stringify({ full_name }),
  });
}

export function deleteDiscipline(id: number): Promise<void> {
  return request<void>(`/catalog/disciplines/${id}`, { method: "DELETE" });
}

export function deleteTeacher(id: number): Promise<void> {
  return request<void>(`/catalog/teachers/${id}`, { method: "DELETE" });
}
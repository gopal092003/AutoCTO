export type ProjectStatus =
  | "new"
  | "uploaded"
  | "processing"
  | "completed"
  | "failed";

export interface Project {
  id: string;

  user_id: string;

  title: string;

  status: ProjectStatus;

  pdf_url: string | null;

  zip_url: string | null;

  created_at: string;
}
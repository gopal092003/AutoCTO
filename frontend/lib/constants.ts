export const MAX_PROJECTS = 3;

export const MAX_FILE_SIZE = 10 * 1024 * 1024;

export const ACCEPTED_FILE_TYPES = [
  "application/pdf",
];

export const PROJECT_STATUS = {
  NEW: "new",
  UPLOADED: "uploaded",
  PROCESSING: "processing",
  COMPLETED: "completed",
  FAILED: "failed",
} as const;
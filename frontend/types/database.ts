export type Json =
  | string
  | number
  | boolean
  | null
  | { [key: string]: Json | undefined }
  | Json[];

export interface Database {
  public: {
    Tables: {
      profiles: {
        Row: {
          id: string;
          email: string;
          full_name: string | null;
          created_at: string;
        };

        Insert: {
          id: string;
          email: string;
          full_name?: string | null;
          created_at?: string;
        };

        Update: {
          email?: string;
          full_name?: string | null;
          created_at?: string;
        };
      };

      projects: {
        Row: {
          id: string;

          user_id: string;

          title: string;

          status:
            | "new"
            | "uploaded"
            | "processing"
            | "completed"
            | "failed";

          pdf_url: string | null;

          zip_url: string | null;

          created_at: string;
        };

        Insert: {
          id?: string;

          user_id: string;

          title: string;

          status?: "new";

          pdf_url?: string | null;

          zip_url?: string | null;

          created_at?: string;
        };

        Update: {
          title?: string;

          status?:
            | "new"
            | "uploaded"
            | "processing"
            | "completed"
            | "failed";

          pdf_url?: string | null;

          zip_url?: string | null;
        };
      };
    };
  };
}
"use server";

import { createClient } from "@/lib/supabase/server";

export async function uploadPDF(
  projectId: string,
  file: File
) {
  const supabase = await createClient();

  const path = `pdfs/${projectId}.pdf`;

  const { error } = await supabase.storage
    .from("pdfs")
    .upload(path, file, {
      upsert: true,
    });

  if (error) throw error;

  const { data } = supabase.storage
    .from("pdfs")
    .getPublicUrl(path);

  await supabase
    .from("projects")
    .update({
      pdf_url: data.publicUrl,
      status: "uploaded",
    })
    .eq("id", projectId);

  return data.publicUrl;
}

export async function saveZip(
  projectId: string,
  zipUrl: string
) {
  const supabase = await createClient();

  await supabase
    .from("projects")
    .update({
      zip_url: zipUrl,
      status: "completed",
    })
    .eq("id", projectId);
}
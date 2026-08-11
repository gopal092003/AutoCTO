"use server";

import { createClient } from "@/lib/supabase/server";

export async function getProjects() {
  const supabase = await createClient();

  const {
    data: { user },
  } = await supabase.auth.getUser();

  if (!user) return [];

  const { data } = await supabase
    .from("projects")
    .select("*")
    .eq("user_id", user.id)
    .order("created_at", { ascending: false });

  return data ?? [];
}

export async function createProject(title: string) {
  const supabase = await createClient();

  const {
    data: { user },
  } = await supabase.auth.getUser();

  if (!user) throw new Error("Unauthorized");

  return await supabase.from("projects").insert({
    user_id: user.id,
    title,
    status: "new",
  });
}

export async function getProject(id: string) {
  const supabase = await createClient();

  const { data } = await supabase
    .from("projects")
    .select("*")
    .eq("id", id)
    .single();

  return data;
}

export async function deleteProject(id: string) {
  const supabase = await createClient();

  await supabase
    .from("projects")
    .delete()
    .eq("id", id);
}
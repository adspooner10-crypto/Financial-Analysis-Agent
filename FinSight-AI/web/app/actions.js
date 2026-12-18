"use server";

import { redirect } from "next/navigation";
import { revalidatePath } from "next/cache";
import { createClient } from "../lib/supabase";

export async function signIn(formData) {
  const supabase = await createClient();
  const { error } = await supabase.auth.signInWithPassword({
    email: String(formData.get("email") || ""),
    password: String(formData.get("password") || ""),
  });
  if (error) redirect("/login?error=signin");
  redirect("/");
}

export async function signUp(formData) {
  const supabase = await createClient();
  const siteUrl = process.env.SITE_URL;
  if (!siteUrl) redirect("/login?error=signup");
  const { data, error } = await supabase.auth.signUp({
    email: String(formData.get("email") || ""),
    password: String(formData.get("password") || ""),
    options: { emailRedirectTo: new URL("/auth/callback", siteUrl).toString() },
  });
  if (error) redirect("/login?error=signup");
  if (data.session) redirect("/");
  redirect("/login?notice=confirm");
}

export async function signOut() {
  const supabase = await createClient();
  const { error } = await supabase.auth.signOut();
  if (error) redirect("/?error=signout");
  redirect("/login");
}

export async function addTransaction(formData) {
  const supabase = await createClient();
  const { data: { user }, error: authError } = await supabase.auth.getUser();
  if (authError || !user) redirect("/login");
  const profile = String(formData.get("profile_type") || "");
  const direction = String(formData.get("direction") || "");
  const amount = String(formData.get("amount") || "");
  const transaction_date = String(formData.get("transaction_date") || "");
  const description = String(formData.get("description") || "").trim();
  const category = String(formData.get("category") || "").trim();
  if (!["personal", "business"].includes(profile) || !["income", "expense"].includes(direction) ||
      !/^(?:\d{1,12})(?:\.\d{1,2})?$/.test(amount) || Number(amount) <= 0 ||
      !/^\d{4}-\d{2}-\d{2}$/.test(transaction_date) ||
      !description || description.length > 200 || !category || category.length > 100) {
    redirect("/?error=invalid");
  }
  const { error } = await supabase.from("transactions").insert({
    user_id: user.id, profile_type: profile, direction, amount, transaction_date, description, category,
  });
  if (error) {
    console.error("Transaction insert failed:", error.code);
    redirect(`/?profile=${profile}&error=save`);
  }
  revalidatePath("/");
  redirect(`/?profile=${profile}&notice=saved`);
}

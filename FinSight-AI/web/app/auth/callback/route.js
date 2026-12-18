import { NextResponse } from "next/server";
import { createClient } from "../../../lib/supabase";

export async function GET(request) {
  const code = request.nextUrl.searchParams.get("code");
  if (code) {
    const supabase = await createClient();
    const { error } = await supabase.auth.exchangeCodeForSession(code);
    if (!error) return NextResponse.redirect(new URL("/", request.url));
    console.error("Email confirmation failed:", error.code);
  }
  return NextResponse.redirect(new URL("/login?error=confirmation", request.url));
}

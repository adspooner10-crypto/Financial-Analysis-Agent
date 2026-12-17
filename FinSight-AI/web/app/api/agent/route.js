import { NextResponse } from "next/server";
import { createClient } from "../../../lib/supabase";
import { getTransactions } from "../../../lib/transactions";

export async function POST(request) {
  if (request.headers.get("origin") !== request.nextUrl.origin) {
    return NextResponse.json({ error: "Invalid request origin." }, { status: 403 });
  }
  const supabase = await createClient();
  const { data: { user }, error: authError } = await supabase.auth.getUser();
  if (authError || !user) return NextResponse.json({ error: "Sign in to use the assistant." }, { status: 401 });
  let body;
  try {
    body = await request.json();
  } catch {
    return NextResponse.json({ error: "Invalid JSON request." }, { status: 400 });
  }
  const question = typeof body?.question === "string" ? body.question.trim() : "";
  const profile = body?.profile_type;
  if (question.length < 3 || question.length > 1000 || !["personal", "business"].includes(profile)) {
    return NextResponse.json({ error: "Provide a question (3–1000 characters) and a valid profile." }, { status: 400 });
  }
  const serviceUrl = process.env.AGENT_SERVICE_URL;
  const token = process.env.AGENT_SERVICE_TOKEN;
  if (!serviceUrl || !token) {
    return NextResponse.json({ error: "The agent service is not configured." }, { status: 503 });
  }
  let url;
  try {
    url = new URL("/agent/execute", serviceUrl);
  } catch {
    return NextResponse.json({ error: "The agent service URL is invalid." }, { status: 503 });
  }
  if (url.protocol !== "https:" && !(url.protocol === "http:" && ["localhost", "127.0.0.1", "::1"].includes(url.hostname))) {
    return NextResponse.json({ error: "The agent service requires HTTPS outside localhost." }, { status: 503 });
  }
  let transactions;
  try {
    transactions = await getTransactions(supabase, user.id, profile);
  } catch (error) {
    return NextResponse.json({ error: error.message }, { status: 503 });
  }
  if (!transactions.length) {
    return NextResponse.json({ error: "Add a transaction to this profile before asking the assistant." }, { status: 422 });
  }
  try {
    const response = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
      body: JSON.stringify({
        question,
        profile_type: profile,
        transactions: transactions.map(({ profile_type, transaction_date, category, direction, amount }) =>
          ({ profile_type, transaction_date, category, direction, amount })),
      }),
      cache: "no-store",
      signal: AbortSignal.timeout(30000),
      redirect: "error",
    });
    const result = await response.json();
    if (!response.ok) {
      console.error("Agent service failed:", response.status);
      return NextResponse.json(
        { error: response.status === 422 ? "The assistant cannot answer with the available data. Forecasts require at least three months of history." : "The assistant is unavailable. Try again later." },
        { status: response.status === 422 ? 422 : 502 },
      );
    }
    if (typeof result.response !== "string") throw new Error("Invalid agent response.");
    return NextResponse.json({ response: result.response });
  } catch (error) {
    console.error("Agent service request failed:", error.name);
    return NextResponse.json({ error: "The assistant is unavailable. Try again later." }, { status: 502 });
  }
}

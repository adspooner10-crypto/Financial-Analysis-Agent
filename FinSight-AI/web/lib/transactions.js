export const MAX_TRANSACTIONS = 1000;

export async function getTransactions(supabase, userId, profile) {
  const { data, error, count } = await supabase
    .from("transactions")
    .select("id, profile_type, transaction_date, description, category, direction, amount", { count: "exact" })
    .eq("user_id", userId)
    .eq("profile_type", profile)
    .order("transaction_date", { ascending: false })
    .order("id", { ascending: false })
    .limit(MAX_TRANSACTIONS);
  if (error) throw new Error("Could not load transactions. Check your database setup.");
  if (count > MAX_TRANSACTIONS) {
    throw new Error(`This profile has more than ${MAX_TRANSACTIONS} transactions. Narrow the dataset before analysis.`);
  }
  return data;
}

import test from "node:test";
import assert from "node:assert/strict";
import { summarize } from "../lib/finance.mjs";

test("sums income, expenses, categories, and months in cents", () => {
  const result = summarize([
    { amount: "0.10", direction: "income", transaction_date: "2026-01-01", category: "salary" },
    { amount: "0.20", direction: "income", transaction_date: "2026-01-02", category: "salary" },
    { amount: "0.15", direction: "expense", transaction_date: "2026-02-01", category: "rent" },
  ]);
  assert.equal(result.income, 30);
  assert.equal(result.expenses, 15);
  assert.equal(result.net, 15);
  assert.deepEqual(result.categories, [{ category: "rent", amount: 15 }]);
  assert.equal(result.months.length, 2);
});

test("rejects invalid transaction directions", () => {
  assert.throws(() => summarize([{ amount: "1.00", direction: "transfer", transaction_date: "2026-01-01" }]));
});

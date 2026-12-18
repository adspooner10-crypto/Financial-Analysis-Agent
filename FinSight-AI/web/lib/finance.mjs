export function summarize(transactions) {
  let income = 0;
  let expenses = 0;
  const categories = new Map();
  const months = new Map();
  for (const transaction of transactions) {
    const cents = Math.round(Number(transaction.amount) * 100);
    if (!Number.isSafeInteger(cents) || cents <= 0) {
      throw new Error("Invalid transaction amount.");
    }
    const month = transaction.transaction_date.slice(0, 7);
    const monthly = months.get(month) || { month, income: 0, expenses: 0 };
    if (transaction.direction === "income") {
      income += cents;
      monthly.income += cents;
    } else if (transaction.direction === "expense") {
      expenses += cents;
      monthly.expenses += cents;
      categories.set(transaction.category, (categories.get(transaction.category) || 0) + cents);
    } else {
      throw new Error("Invalid transaction direction.");
    }
    months.set(month, monthly);
  }
  if (![income, expenses].every(Number.isSafeInteger)) {
    throw new Error("Transaction totals exceed the supported precision.");
  }
  return {
    income,
    expenses,
    net: income - expenses,
    categories: [...categories].map(([category, amount]) => ({ category, amount })).sort((a, b) => b.amount - a.amount),
    months: [...months.values()].sort((a, b) => a.month.localeCompare(b.month)),
  };
}

export function formatMoney(cents) {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(cents / 100);
}

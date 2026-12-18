import Link from "next/link";
import { redirect } from "next/navigation";
import { addTransaction, signOut } from "./actions";
import Assistant from "./assistant";
import { createClient } from "../lib/supabase";
import { getTransactions } from "../lib/transactions";
import { formatMoney, summarize } from "../lib/finance.mjs";

export const dynamic = "force-dynamic";

function Metric({ label, value, note, accent }) {
  return <article className="card metric"><div className="metric-label">{label}<span>↗</span></div><div className={accent ? "metric-value accent" : "metric-value"}>{value}</div><div className="metric-note">{note}</div></article>;
}

export default async function Dashboard({ searchParams }) {
  const params = await searchParams;
  const profile = params.profile === "business" ? "business" : "personal";
  const supabase = await createClient();
  const { data: { user }, error: authError } = await supabase.auth.getUser();
  if (authError || !user) redirect("/login");
  let transactions = [];
  let loadError = "";
  try {
    transactions = await getTransactions(supabase, user.id, profile);
  } catch (error) {
    loadError = error.message;
  }
  const stats = summarize(transactions);
  const maxMonth = Math.max(1, ...stats.months.flatMap((month) => [month.income, month.expenses]));
  const recent = transactions.slice(0, 5);
  const today = new Date().toISOString().slice(0, 10);
  const initial = (user.email || "U").slice(0, 1).toUpperCase();

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand"><span className="brand-mark">F</span> finsight <span className="brand-ai">/ AI</span></div>
        <div className="side-label">WORKSPACE</div>
        <nav className="nav"><a className="nav-active" href="#overview"><span>◫</span> Overview</a><a href="#transactions"><span>≡</span> Transactions</a><a href="#assistant"><span>✳</span> AI assistant</a></nav>
        <div className="side-note"><span className="side-note-icon">✳</span><strong>See the whole picture.</strong><p>Better decisions start with a clearer view of your finances.</p><a href="#assistant">Explore your insights ↗</a></div>
        <div className="side-bottom"><div className="avatar">{initial}</div><div className="user-info"><strong>My workspace</strong><small>{user.email}</small></div><form action={signOut}><button className="signout" title="Sign out">↪</button></form></div>
      </aside>
      <main className="main-content" id="overview">
        <header className="topbar"><div><span className="breadcrumb">Workspace</span><span className="breadcrumb-sep">/</span><strong>Overview</strong></div><div className="topbar-right"><span className="status-dot" /> YOUR PRIVATE WORKSPACE <span className="top-avatar">{initial}</span></div></header>
        <div className="content">
          <div className="heading-row"><div><div className="eyebrow">YOUR FINANCIAL PICTURE <span className="eyebrow-line" /></div><h1>Overview<span className="accent">.</span></h1><p className="lead">A little more clarity for the decisions ahead.</p></div><div className="profile-switch"><Link className={profile === "personal" ? "selected" : ""} href="/?profile=personal">Personal</Link><Link className={profile === "business" ? "selected" : ""} href="/?profile=business">Business</Link></div></div>
          {loadError && <div className="alert" role="alert">{loadError}</div>}
          {params.error && <div className="alert" role="alert">{params.error === "invalid" ? "Check the transaction fields and try again." : "Unable to save changes. Please try again."}</div>}
          {params.notice === "saved" && <div className="notice">Transaction added successfully.</div>}
          {!loadError && <div className="metrics"><Metric label="TOTAL INCOME" value={formatMoney(stats.income)} note="Across all recorded transactions" /><Metric label="TOTAL EXPENSES" value={formatMoney(stats.expenses)} note="Across all recorded transactions" /><Metric label="NET CASH FLOW" value={formatMoney(stats.net)} note="Income minus expenses" accent /><Metric label="TRANSACTIONS" value={transactions.length.toLocaleString("en-US")} note={`${profile === "personal" ? "Personal" : "Business"} profile`} /></div>}
          <div className="overview-grid">
            <section className="card chart-card"><div className="section-head"><div><div className="eyebrow">THE BIG PICTURE</div><h2>Cash flow over time</h2><p className="muted">Monthly income and expenses</p></div><div className="legend"><span><i className="legend-income" /> Income</span><span><i className="legend-expense" /> Expenses</span></div></div>
              {stats.months.length ? <div className="chart" aria-label="Monthly cash flow chart">{stats.months.slice(-12).map((month) => <div className="chart-column" key={month.month}><div className="bar-pair"><div className="bar income-bar" style={{ height: `${month.income / maxMonth * 100}%` }} title={`Income ${formatMoney(month.income)}`} /><div className="bar expense-bar" style={{ height: `${month.expenses / maxMonth * 100}%` }} title={`Expenses ${formatMoney(month.expenses)}`} /></div><span>{month.month.slice(5)}/{month.month.slice(2, 4)}</span></div>)}</div> : <div className="empty-chart"><span>◫</span><strong>No cash flow yet</strong><p>Add your first transaction to see your monthly activity.</p></div>}
              <div className="chart-caption">Showing up to the latest 12 recorded months · USD</div>
            </section>
            <section className="card spending-card"><div className="section-head"><div><div className="eyebrow">WHERE IT GOES</div><h2>Expense breakdown</h2><p className="muted">Your top spending categories</p></div><span className="icon-box">↗</span></div>
              {stats.categories.length ? <div className="categories">{stats.categories.slice(0, 5).map((item, index) => <div className="category" key={item.category}><div className="category-head"><span><i className={`category-dot color-${index}`} />{item.category.replaceAll("_", " ")}</span><strong>{formatMoney(item.amount)}</strong></div><div className="progress"><div className={`progress-fill color-${index}`} style={{ width: `${item.amount / stats.expenses * 100}%` }} /></div><small>{(item.amount / stats.expenses * 100).toFixed(1)}% of total expenses</small></div>)}</div> : <div className="empty-spending"><span>◌</span><p>Your expense categories will appear here.</p></div>}
            </section>
          </div>
          <div className="bottom-grid">
            <section className="card transactions-card" id="transactions"><div className="section-head"><div><div className="eyebrow">YOUR ACTIVITY</div><h2>Recent transactions</h2></div><span className="subtle">{transactions.length} total</span></div>
              {recent.length ? <div className="transaction-list">{recent.map((item) => <div className="transaction" key={item.id}><span className={`transaction-icon ${item.direction}`}>{item.direction === "income" ? "↙" : "↗"}</span><div className="transaction-detail"><strong>{item.description}</strong><small>{item.category.replaceAll("_", " ")} · {item.transaction_date}</small></div><strong className={item.direction === "income" ? "accent" : ""}>{item.direction === "income" ? "+" : "−"}{formatMoney(Math.round(Number(item.amount) * 100))}</strong></div>)}</div> : <p className="empty-text">No transactions in this profile yet.</p>}
              <details className="add-transaction"><summary>+ Add a transaction</summary><form action={addTransaction} className="transaction-form"><input type="hidden" name="profile_type" value={profile} /><label>Description<input name="description" maxLength={200} required placeholder="e.g. Monthly rent" /></label><label>Category<input name="category" maxLength={100} required placeholder="e.g. rent" /></label><label>Amount (USD)<input name="amount" type="number" min="0.01" max="999999999999.99" step="0.01" required placeholder="0.00" /></label><label>Date<input name="transaction_date" type="date" defaultValue={today} required /></label><label>Type<select name="direction" defaultValue="expense"><option value="expense">Expense</option><option value="income">Income</option></select></label><button className="primary" type="submit">Add transaction</button></form></details>
            </section>
            <Assistant key={profile} profile={profile} disabled={!transactions.length || !!loadError} />
          </div>
          <footer>FinSight AI <span>•</span> Informational only, not financial advice. <span>•</span> USD transactions only.</footer>
        </div>
      </main>
    </div>
  );
}

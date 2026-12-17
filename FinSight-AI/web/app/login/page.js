import { signIn, signUp } from "../actions";

export default async function Login({ searchParams }) {
  const { error, notice } = await searchParams;
  return (
    <main className="login-shell">
      <section className="login-intro">
        <div className="brand"><span className="brand-mark">F</span> finsight <span className="brand-ai">/ AI</span></div>
        <div>
          <div className="eyebrow"><span className="status-dot" /> FINANCIAL INTELLIGENCE</div>
          <h1>Clarity for your<br /><em>next move.</em></h1>
          <p>Bring your financial picture into focus. Understand cash flow, explore spending, and ask better questions.</p>
        </div>
        <div className="login-foot">A more informed perspective, every day.</div>
      </section>
      <section className="login-form-wrap">
        <div className="login-form">
          <div className="eyebrow">WELCOME TO FINSIGHT</div>
          <h2>Sign in to your workspace</h2>
          <p>Access your private financial overview.</p>
          {error && <div className="alert" role="alert">{error === "signin" ? "Unable to sign in. Check your credentials." : error === "confirmation" ? "Unable to confirm your email. Please try signing in again." : "Unable to create your account. Check your details and try again."}</div>}
          {notice === "confirm" && <div className="notice">If email confirmation is enabled, check your inbox before signing in.</div>}
          <form>
            <label>Email address<input name="email" type="email" required autoComplete="email" placeholder="you@example.com" /></label>
            <label>Password<input name="password" type="password" required minLength={6} autoComplete="current-password" placeholder="Enter your password" /></label>
            <button className="primary full" formAction={signIn}>Sign in <span>→</span></button>
            <button className="secondary full" formAction={signUp}>Create an account</button>
          </form>
          <p className="fine-print">Your workspace is private. Financial insights are informational and not professional advice.</p>
        </div>
      </section>
    </main>
  );
}

import "./globals.css";

export const metadata = {
  title: "FinSight | Financial intelligence",
  description: "A clearer view of your finances.",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}

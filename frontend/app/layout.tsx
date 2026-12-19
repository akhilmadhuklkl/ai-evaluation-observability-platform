import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI Evaluation Observatory",
  description: "Evaluation runs, quality metrics, and trace inspection",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}

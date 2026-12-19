import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "TraceLens — AI Quality Console",
  description: "Evaluate, inspect, and improve AI application quality",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}

import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Analytics Platform",
  description: "Real-time analytics and reporting workspace"
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}

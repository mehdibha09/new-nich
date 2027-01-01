import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";

export const metadata: Metadata = {
  title: "PATCHED · Studio",
  description: "Current videos, diagnosis and results log for the PATCHED channel.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className="bg-[#070a14] text-slate-100 antialiased">{children}</body>
    </html>
  );
}

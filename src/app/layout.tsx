import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";

export const metadata: Metadata = {
  title: "PATCHED · Channel studio",
  description: "Research, production and publishing hub for the PATCHED short-video channel.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className="bg-[#070a14] text-slate-100 antialiased">{children}</body>
    </html>
  );
}

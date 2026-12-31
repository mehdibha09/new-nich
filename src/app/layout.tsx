import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";

export const metadata: Metadata = {
  title: "PATCHED · Launch kit",
  description: "Artwork, channel text, videos and calendar for the PATCHED channel.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className="bg-[#070a14] text-slate-100 antialiased">{children}</body>
    </html>
  );
}

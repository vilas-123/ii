import type { Metadata } from "next";
import "./globals.css";
import { Plus_Jakarta_Sans } from "next/font/google";
import React from "react";
import { NuqsAdapter } from "nuqs/adapters/next/app";

const plusJakarta = Plus_Jakarta_Sans({
  subsets: ["latin"],
  preload: true,
  display: "swap",
});

export const metadata: Metadata = {
  title: "ASMI",
  description: "ASMI",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className={`${plusJakarta.className} min-h-screen bg-background antialiased [text-rendering:optimizeLegibility]`}>
        <NuqsAdapter>{children}</NuqsAdapter>
      </body>

    </html>
  );
}

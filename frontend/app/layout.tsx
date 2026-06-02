import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Scraper Studio",
  description: "No-code visual web scraping with Playwright",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="antialiased bg-gray-50">{children}</body>
    </html>
  );
}

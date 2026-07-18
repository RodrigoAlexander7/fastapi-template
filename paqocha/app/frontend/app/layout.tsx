import type { Metadata } from "next";

import "./fonts.css";
import "./globals.css";

import Navbar from "@/components/Navbar";

export const metadata: Metadata = {

  title: "Paqocha | Learn Quechua",
  description: "Video gallery to practice Quechua with curated lessons.",

};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html
      lang="en"
      className="h-full antialiased"
    >
      <body className="bg-background text-foreground">
        <Navbar />
        <main>{children}</main>
      </body>
    </html>
  );
}

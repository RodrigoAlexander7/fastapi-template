import { locales } from "@/app/lib/i18n";
import type { LayoutProps } from "@/app/types";

export async function generateStaticParams() {
  return locales.map((lang) => ({ lang }));
}

export default async function RootLayout({
  children,
}: LayoutProps<"/learn-watching/[lang]">) {
  return children;
}

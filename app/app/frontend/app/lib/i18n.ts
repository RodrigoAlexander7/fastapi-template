export const locales = ["qu", "es", "en"] as const;

export type Locale = (typeof locales)[number];

export const hasLocale = (value: string): value is Locale =>
  locales.includes(value as Locale);

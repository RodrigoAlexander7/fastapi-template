export type PageProps<T extends string> = {
  params: Promise<Record<string, string>>;
  searchParams?: Promise<Record<string, string | string[]>>;
};

export type LayoutProps<T extends string> = {
  children: React.ReactNode;
};

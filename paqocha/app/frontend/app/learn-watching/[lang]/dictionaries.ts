import "server-only";

import type { Locale } from "@/app/lib/i18n";

const dictionaries = {
  en: {
    common: () =>
      import("../../[lang]/dictionaries/en/common.json").then((module) => module.default),
    controls: () =>
      import("../../[lang]/dictionaries/en/controls.json").then(
        (module) => module.default
      ),
    sidebar: () =>
      import("../../[lang]/dictionaries/en/sidebar.json").then((module) => module.default),
  },
  es: {
    common: () =>
      import("../../[lang]/dictionaries/es/common.json").then((module) => module.default),
    controls: () =>
      import("../../[lang]/dictionaries/es/controls.json").then(
        (module) => module.default
      ),
    sidebar: () =>
      import("../../[lang]/dictionaries/es/sidebar.json").then((module) => module.default),
  },
  qu: {
    common: () =>
      import("../../[lang]/dictionaries/qu/common.json").then((module) => module.default),
    controls: () =>
      import("../../[lang]/dictionaries/qu/controls.json").then(
        (module) => module.default
      ),
    sidebar: () =>
      import("../../[lang]/dictionaries/qu/sidebar.json").then((module) => module.default),
  },
} satisfies Record<
  Locale,
  {
    common: () => Promise<unknown>;
    controls: () => Promise<unknown>;
    sidebar: () => Promise<unknown>;
  }
>;

export const getDictionary = async (locale: Locale) => {
  const loaders = dictionaries[locale];
  const [common, controls, sidebar] = await Promise.all([
    loaders.common(),
    loaders.controls(),
    loaders.sidebar(),
  ]);

  return {
    common: common as {
      page: { title: string; description: string };
      languages: Record<Locale, string>;
    },
    controls: controls as {
      actions: { files: string; share: string };
      shareMenu: {
        title: string;
        facebook: string;
        whatsapp: string;
        twitter: string;
      };
    },
    sidebar: sidebar as {
      title: string;
      introLabel: string;
    },
  };
};

export type Dictionary = Awaited<ReturnType<typeof getDictionary>>;

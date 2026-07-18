import { notFound } from "next/navigation";
import type { PageProps } from "@/app/types";

import VideoGallery from "@/components/video-gallery/VideoGallery";
import { getDictionary } from "./dictionaries";
import { getVideoRepository } from "@/app/lib/videos";
import { hasLocale, locales } from "@/app/lib/i18n";

export default async function Page({ params }: PageProps<"/learn-watching/[lang]">) {
  const { lang } = await params;

  if (!hasLocale(lang)) {
    notFound();
  }

  const dictionary = await getDictionary(lang);
  const videoRepository = getVideoRepository();
  const videos = await videoRepository.getVideos(lang);

  return (
    <section className="w-full px-4 py-8 sm:px-6 lg:px-7 lg:py-4">
      <div className="mx-auto flex w-full max-w-[1440px] flex-col gap-8">
        <VideoGallery
          lang={lang}
          locales={locales}
          videos={videos}
          ui={{
            page: dictionary.common.page,
            languages: dictionary.common.languages,
            actions: dictionary.controls.actions,
            shareMenu: dictionary.controls.shareMenu,
            sidebar: dictionary.sidebar,
          }}
        />
      </div>
    </section>
  );
}

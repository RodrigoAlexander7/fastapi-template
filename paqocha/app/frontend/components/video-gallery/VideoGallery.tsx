"use client";

import { useEffect, useMemo, useState } from "react";
import { useRouter, usePathname } from "next/navigation";
import { FileDown, RotateCcw, RotateCw, Share2 } from "lucide-react";

import type { Locale } from "@/app/lib/i18n";
import type { Video } from "@/app/lib/videos/types";
import { getYouTubeEmbedUrl } from "@/app/lib/youtube";

import VideoPlayer from "./VideoPlayer";
import VideoSidebar from "./VideoSidebar";

type VideoGalleryProps = {
  lang: Locale;
  locales: readonly Locale[];
  videos: Video[];
  ui: {
    page: {
      title: string;
      description: string;
    };
    languages: Record<Locale, string>;
    actions: {
      files: string;
      share: string;
    };
    shareMenu: {
      title: string;
      facebook: string;
      whatsapp: string;
      twitter: string;
    };
    sidebar: {
      title: string;
      introLabel: string;
    };
  };
};

const buildShareLinks = (url: string, title: string) => ({
  facebook: `https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(
    url
  )}`,
  whatsapp: `https://wa.me/?text=${encodeURIComponent(`${title} ${url}`)}`,
  twitter: `https://twitter.com/intent/tweet?url=${encodeURIComponent(
    url
  )}&text=${encodeURIComponent(title)}`,
});

export default function VideoGallery({
  lang,
  locales,
  videos,
  ui,
}: VideoGalleryProps) {
  const router = useRouter();
  const pathname = usePathname();
  const [selectedVideoId, setSelectedVideoId] = useState(videos[0]?.id ?? "");
  const [isShareOpen, setIsShareOpen] = useState(false);

  useEffect(() => {
    setSelectedVideoId(videos[0]?.id ?? "");
    setIsShareOpen(false);
  }, [videos]);

  const selectedVideo =
    videos.find((video) => video.id === selectedVideoId) ?? videos[0];

  const currentIndex = locales.indexOf(lang);
  const prevLang = locales[(currentIndex - 1 + locales.length) % locales.length];
  const nextLang = locales[(currentIndex + 1) % locales.length];

  const embedUrl = selectedVideo
    ? getYouTubeEmbedUrl(selectedVideo.videoUrl)
    : null;

  const shareLinks = useMemo(() => {
    if (!selectedVideo) return null;
    return buildShareLinks(selectedVideo.videoUrl, selectedVideo.title);
  }, [selectedVideo]);

  const handleLanguageChange = (target: Locale) => {
    const isLearnWatching = pathname.startsWith('/learn-watching');
    const newPath = isLearnWatching 
      ? `/learn-watching/${target}` 
      : `/${target}`;
    router.push(newPath);
  };

  const handleShareClick = async () => {
    if (!selectedVideo) return;

    if (typeof navigator !== "undefined" && navigator.share) {
      try {
        await navigator.share({
          title: selectedVideo.title,
          text: selectedVideo.description,
          url: selectedVideo.videoUrl,
        });
        return;
      } catch {
        setIsShareOpen(true);
        return;
      }
    }

    setIsShareOpen((open) => !open);
  };

  return (
    <div className="flex w-full flex-col gap-8">
      <header className="flex flex-col gap-2">
        <h1 className="text-3xl font-semibold text-white sm:text-4xl">
          {ui.page.title}
        </h1>
      </header>

      <div className="grid gap-6 xl:grid-cols-[8fr_4fr]">
        <div className="flex flex-col gap-5 rounded-2xl border border-border/70 bg-background-container/70 p-5 sm:p-7">
          <VideoPlayer video={selectedVideo} embedUrl={embedUrl} />

          <div className="flex flex-wrap items-center justify-between gap-4">
            <div className="flex flex-col items-center gap-2">
              <button
                type="button"
                onClick={() => handleLanguageChange(prevLang)}
                className="rounded-full p-3 transition-all duration-200 hover:opacity-90"
                style={{ 
                  backgroundColor: 'var(--primary)',
                  color: 'var(--background)',
                  border: 'none',
                  cursor: 'pointer',
                }}
              >
                <RotateCcw className="h-5 w-5" />
              </button>
              <span className="text-xs font-medium text-zinc-300">
                {ui.languages[prevLang]}
              </span>
            </div>

            <div className="flex flex-1 items-center justify-center gap-3">
              <button
                type="button"
                className="flex items-center gap-2 rounded-full bg-[#E5E4DA] px-6 py-2 text-sm font-medium text-black transition hover:brightness-95"
              >
                <FileDown className="h-4 w-4" />
                {ui.actions.files}
              </button>

              <div className="relative">
                <button
                  type="button"
                  onClick={handleShareClick}
                  className="flex items-center gap-2 rounded-full bg-[#E5E4DA] px-6 py-2 text-sm font-medium text-black transition hover:brightness-95"
                >
                  <Share2 className="h-4 w-4" />
                  {ui.actions.share}
                </button>

                {isShareOpen && shareLinks ? (
                  <div className="absolute right-0 top-full z-20 mt-3 w-48 rounded-2xl border border-border bg-background-container p-3 shadow-lg">
                    <p className="text-xs font-semibold uppercase tracking-wide text-zinc-300">
                      {ui.shareMenu.title}
                    </p>
                    <div className="mt-2 flex flex-col gap-2 text-sm">
                      <a
                        href={shareLinks.facebook}
                        target="_blank"
                        rel="noreferrer"
                        className="rounded-lg px-3 py-2 text-zinc-200 transition hover:bg-zinc-800"
                      >
                        {ui.shareMenu.facebook}
                      </a>
                      <a
                        href={shareLinks.whatsapp}
                        target="_blank"
                        rel="noreferrer"
                        className="rounded-lg px-3 py-2 text-zinc-200 transition hover:bg-zinc-800"
                      >
                        {ui.shareMenu.whatsapp}
                      </a>
                      <a
                        href={shareLinks.twitter}
                        target="_blank"
                        rel="noreferrer"
                        className="rounded-lg px-3 py-2 text-zinc-200 transition hover:bg-zinc-800"
                      >
                        {ui.shareMenu.twitter}
                      </a>
                    </div>
                  </div>
                ) : null}
              </div>
            </div>

            <div className="flex flex-col items-center gap-2">
              <button
                type="button"
                onClick={() => handleLanguageChange(nextLang)}
                className="rounded-full p-3 transition-all duration-200 hover:opacity-90"
                style={{ 
                  backgroundColor: 'var(--primary)',
                  color: 'var(--background)',
                  border: 'none',
                  cursor: 'pointer',
                }}
              >
                <RotateCw className="h-5 w-5" />
              </button>
              <span className="text-xs font-medium text-zinc-300">
                {ui.languages[nextLang]}
              </span>
            </div>
          </div>

          <div className="space-y-3">
            <h2 className="font-mono text-2xl font-semibold text-white sm:text-3xl">
              {selectedVideo?.title}
            </h2>
            <p className="text-sm text-zinc-300 sm:text-base">
              {selectedVideo?.description}
            </p>
          </div>
        </div>

        <VideoSidebar
          videos={videos}
          selectedVideoId={selectedVideo?.id ?? ""}
          onSelect={setSelectedVideoId}
          title={ui.sidebar.title}
          introLabel={ui.sidebar.introLabel}
        />
      </div>
    </div>
  );
}

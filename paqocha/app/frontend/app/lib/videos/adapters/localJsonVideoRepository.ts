import "server-only";

import type { Locale } from "@/app/lib/i18n";
import type { VideoRepository } from "../ports";
import type { Video } from "../types";

type LocalVideoEntry = {
  id: string;
  title: string;
  description: string;
  video_url: string;
};

const sources: Record<Locale, () => Promise<LocalVideoEntry[]>> = {
  en: () => import("@/app/data/videos/en.json").then((module) => module.default),
  es: () => import("@/app/data/videos/es.json").then((module) => module.default),
  qu: () => import("@/app/data/videos/qu.json").then((module) => module.default),
};

export class LocalJsonVideoRepository implements VideoRepository {
  async getVideos(locale: Locale): Promise<Video[]> {
    const entries = await sources[locale]();

    return entries.map((entry) => ({
      id: entry.id,
      title: entry.title,
      description: entry.description,
      videoUrl: entry.video_url,
    }));
  }
}

import type { Locale } from "@/app/lib/i18n";
import type { Video } from "./types";

export interface VideoRepository {
  getVideos(locale: Locale): Promise<Video[]>;
}

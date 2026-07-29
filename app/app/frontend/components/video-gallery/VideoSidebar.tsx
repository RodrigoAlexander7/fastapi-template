import { MoreVertical } from "lucide-react";

import type { Video } from "@/app/lib/videos/types";
import { getYouTubeThumbnailUrl } from "@/app/lib/youtube";

type VideoSidebarProps = {
  videos: Video[];
  selectedVideoId: string;
  onSelect: (id: string) => void;
  title: string;
  introLabel: string;
};

export default function VideoSidebar({
  videos,
  selectedVideoId,
  onSelect,
  title,
  introLabel,
}: VideoSidebarProps) {
  return (
    <aside className="flex h-full flex-col gap-4 rounded-2xl border border-border/70 bg-background-container/70 p-4 sm:p-6">
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-semibold uppercase tracking-[0.2em] text-zinc-300">
          {title}
        </h3>
        <span className="text-xs text-zinc-400">{videos.length} videos</span>
      </div>

      <div className="sidebar-scroll flex max-h-[75dvh] flex-col gap-4 overflow-y-auto pr-2">
        {videos.map((video) => {
          const thumbnail = getYouTubeThumbnailUrl(video.videoUrl);
          const isActive = video.id === selectedVideoId;

          return (
            <button
              key={video.id}
              type="button"
              onClick={() => onSelect(video.id)}
              className={`flex w-full items-start gap-4 rounded-2xl border border-transparent p-3 text-left transition hover:bg-zinc-800/80 ${
                isActive ? "bg-zinc-800/80" : "bg-zinc-900/20"
              }`}
            >
              <div className="h-24 w-36 overflow-hidden rounded-xl bg-zinc-900">
                {thumbnail ? (
                  <img
                    src={thumbnail}
                    alt={video.title}
                    className="h-full w-full object-cover"
                    loading="lazy"
                  />
                ) : (
                  <div className="flex h-full w-full items-center justify-center text-xs text-zinc-500">
                    No preview
                  </div>
                )}
              </div>

              <div className="flex flex-1 flex-col gap-2">
                <div className="flex items-start justify-between gap-3">
                  <h4 className="text-sm font-semibold text-white sm:text-base">
                    {video.title}
                  </h4>
                  <MoreVertical className="h-4 w-4 text-zinc-400" />
                </div>
                <div className="text-xs text-zinc-400 sm:text-sm">
                  <span className="mr-2 font-semibold uppercase tracking-[0.2em] text-zinc-500">
                    {introLabel}
                  </span>
                  <span className="line-clamp-2">{video.description}</span>
                </div>
              </div>
            </button>
          );
        })}
      </div>
    </aside>
  );
}

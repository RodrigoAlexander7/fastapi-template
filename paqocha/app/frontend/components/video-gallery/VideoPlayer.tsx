import type { Video } from "@/app/lib/videos/types";

type VideoPlayerProps = {
  video?: Video;
  embedUrl: string | null;
};

export default function VideoPlayer({ video, embedUrl }: VideoPlayerProps) {
  return (
    <div className="overflow-hidden rounded-3xl border border-border bg-black/30">
      <div className="relative aspect-video w-full">
        {embedUrl ? (
          <iframe
            title={video?.title ?? "Video player"}
            src={embedUrl}
            className="h-full w-full"
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
            allowFullScreen
          />
        ) : (
          <div className="flex h-full w-full items-center justify-center bg-zinc-900 text-sm text-zinc-400">
            No preview available
          </div>
        )}
      </div>
    </div>
  );
}

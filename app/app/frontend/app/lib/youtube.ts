export const getYouTubeVideoId = (url: string): string | null => {
  try {
    const parsedUrl = new URL(url);

    if (parsedUrl.hostname.includes("youtu.be")) {
      const id = parsedUrl.pathname.replace("/", "");
      return id.length > 0 ? id : null;
    }

    if (parsedUrl.hostname.includes("youtube.com")) {
      const id = parsedUrl.searchParams.get("v");
      return id && id.length > 0 ? id : null;
    }
  } catch {
    return null;
  }

  return null;
};

export const getYouTubeEmbedUrl = (url: string): string | null => {
  const id = getYouTubeVideoId(url);
  return id ? `https://www.youtube.com/embed/${id}` : null;
};

export const getYouTubeThumbnailUrl = (url: string): string | null => {
  const id = getYouTubeVideoId(url);
  return id ? `https://img.youtube.com/vi/${id}/maxresdefault.jpg` : null;
};

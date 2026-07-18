import type { VideoRepository } from "./ports";
import { LocalJsonVideoRepository } from "./adapters/localJsonVideoRepository";

export const getVideoRepository = (): VideoRepository =>
  new LocalJsonVideoRepository();

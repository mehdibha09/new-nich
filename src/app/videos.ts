export type Video = { id: string; name: string; kind: "short" | "long"; seconds: number };

/** Videos whose results can be logged. Add the next one only after reading these. */
export const VIDEOS: Video[] = [
  { id: "001-voyager-chip", name: "Short 1 · Voyager (posted)", kind: "short", seconds: 66 },
  { id: "003-apollo-13", name: "Short 2 · Apollo 13", kind: "short", seconds: 28 },
  { id: "L01-voyager-full", name: "Long 1 · Voyager full story", kind: "long", seconds: 325 },
];

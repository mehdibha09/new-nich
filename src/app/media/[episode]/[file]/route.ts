import { createReadStream } from "node:fs";
import { stat } from "node:fs/promises";
import path from "node:path";
import { Readable } from "node:stream";

// Only these episode outputs are ever served.
const TYPES: Record<string, string> = {
  "final.mp4": "video/mp4",
  "cover.jpg": "image/jpeg",
  "captions.srt": "application/x-subrip",
};

export async function GET(request: Request, { params }: { params: Promise<{ episode: string; file: string }> }) {
  const { episode, file } = await params;
  const type = TYPES[file];
  if (!type || !/^(\d{3}|L\d{2})-[a-z0-9-]+$/.test(episode)) return new Response("Not found", { status: 404 });

  const full = path.join(process.cwd(), "channel", "episodes", episode, file);
  const info = await stat(full).catch(() => null);
  if (!info) return new Response("Not found", { status: 404 });

  const headers: Record<string, string> = { "Content-Type": type, "Accept-Ranges": "bytes" };
  // Byte ranges so video players can seek.
  const range = /^bytes=(\d+)-(\d*)$/.exec(request.headers.get("range") ?? "");
  const start = range ? Number(range[1]) : 0;
  const end = range?.[2] ? Math.min(Number(range[2]), info.size - 1) : info.size - 1;
  if (start >= info.size || start > end) {
    return new Response(null, { status: 416, headers: { "Content-Range": `bytes */${info.size}` } });
  }
  if (range) headers["Content-Range"] = `bytes ${start}-${end}/${info.size}`;
  headers["Content-Length"] = String(end - start + 1);
  const body = Readable.toWeb(createReadStream(full, { start, end })) as ReadableStream;
  return new Response(body, { status: range ? 206 : 200, headers });
}

import { readFile } from "node:fs/promises";
import path from "node:path";

// Only these episode outputs are ever served.
const TYPES: Record<string, string> = {
  "final.mp4": "video/mp4",
  "cover.jpg": "image/jpeg",
  "captions.srt": "application/x-subrip",
};

export async function GET(request: Request, { params }: { params: Promise<{ episode: string; file: string }> }) {
  const { episode, file } = await params;
  const type = TYPES[file];
  if (!type || !/^\d{3}-[a-z0-9-]+$/.test(episode)) return new Response("Not found", { status: 404 });

  let data: Buffer;
  try {
    data = await readFile(path.join(process.cwd(), "channel", "episodes", episode, file));
  } catch {
    return new Response("Not found", { status: 404 });
  }

  const headers: Record<string, string> = { "Content-Type": type, "Accept-Ranges": "bytes" };
  // Byte ranges so video players (Safari in particular) can seek.
  const range = /^bytes=(\d+)-(\d*)$/.exec(request.headers.get("range") ?? "");
  if (range) {
    const start = Number(range[1]);
    const end = range[2] ? Math.min(Number(range[2]), data.length - 1) : data.length - 1;
    if (start >= data.length || start > end) {
      return new Response(null, { status: 416, headers: { "Content-Range": `bytes */${data.length}` } });
    }
    headers["Content-Range"] = `bytes ${start}-${end}/${data.length}`;
    return new Response(new Uint8Array(data.subarray(start, end + 1)), { status: 206, headers });
  }
  return new Response(new Uint8Array(data), { headers });
}

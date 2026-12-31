import { readFile } from "node:fs/promises";
import path from "node:path";

// Only these launch-kit files are ever served.
const FILES: Record<string, string> = {
  "youtube/avatar.png": "image/png",
  "youtube/banner.jpg": "image/jpeg",
  "youtube/watermark.png": "image/png",
  "meta/facebook-cover.jpg": "image/jpeg",
  "calendar.csv": "text/csv; charset=utf-8",
};

export async function GET(_request: Request, { params }: { params: Promise<{ file: string[] }> }) {
  const name = (await params).file.join("/");
  if (!Object.hasOwn(FILES, name)) return new Response("Not found", { status: 404 });
  const data = await readFile(path.join(process.cwd(), "channel", "launch", name));
  return new Response(new Uint8Array(data), { headers: { "Content-Type": FILES[name] } });
}

import { readFile } from "node:fs/promises";
import path from "node:path";
import { desc } from "drizzle-orm";
import { db } from "@/db";
import { videoResults } from "@/db/schema";
import { addResult, deleteResult } from "./actions";
import { CopyButton } from "./copy-button";
import { VIDEOS, type Video } from "./videos";

export const dynamic = "force-dynamic";

const PROBLEMS = [
  ["23.9% stayed, 76.1% swiped", "This is the main problem. Third-party guides treat under 60% as a weak opening; YouTube publishes no pass mark."],
  ["Nothing changes for about 6 seconds", "One dim artist picture with a slow zoom. It looks like a documentary intro."],
  ["The screen never says what it is", "“15,000,000,000 miles away when it broke” names no object. “Voyager” first appears after the hook."],
  ["The ending is given away first", "“They fixed a dying computer” removes the reason to wait."],
  ["66 s, watched 29 s on average", "About 44%, and that average counts only people who did not swipe away."],
];

const SUGGESTIONS = [
  "Open on a real object or photo, with 4 to 6 big words readable with sound off.",
  "Open on the problem, not the solution.",
  "Keep Shorts around 25 to 40 s until more people stay.",
  "Publish the new Short alone, then read it after 48 hours before making another.",
  "Publish the long video, and if your account allows it, set it as the “Related video” on the Voyager Short.",
  "Do not delete or re-upload Short 1. Keep it as the baseline.",
];

const read = (id: string) => readFile(path.join(process.cwd(), "channel", "episodes", id, "publish.md"), "utf8").catch(() => "");

function sections(md: string) {
  return md.split(/^## /m).slice(1).map((part) => {
    const [title, ...rest] = part.split("\n");
    return { title, body: rest.join("\n").trim() };
  });
}

async function VideoCard({ video }: { video: Video }) {
  const base = `/media/${video.id}`;
  const short = video.kind === "short";
  return (
    <article className={`grid gap-6 ${short ? "md:grid-cols-[280px_1fr]" : ""}`}>
      <div>
        <video className={`w-full rounded-2xl bg-black ${short ? "aspect-[9/16]" : "aspect-video"}`} controls playsInline preload="none" poster={`${base}/cover.jpg`} src={`${base}/final.mp4`} />
        <p className="mt-3 flex gap-4 text-sm text-amber-300 underline">
          <a href={`${base}/final.mp4`} download={`${video.id}.mp4`}>Download video</a>
          <a href={`${base}/cover.jpg`} download={`${video.id}-cover.jpg`}>{short ? "Cover" : "Thumbnail"}</a>
          <a href={`${base}/captions.srt`} download={`${video.id}.srt`}>Captions</a>
        </p>
      </div>
      <div className="min-w-0 space-y-3">
        <h3 className="text-xl font-bold">{video.name}</h3>
        {sections(await read(video.id)).map((s) => (
          <div key={s.title} className="rounded-xl border border-white/10 bg-white/5 p-4">
            <div className="flex items-center justify-between gap-3">
              <h4 className="font-semibold">{s.title}</h4>
              <CopyButton text={s.body} />
            </div>
            <p className="mt-2 whitespace-pre-wrap break-words text-sm text-slate-300">{s.body}</p>
          </div>
        ))}
      </div>
    </article>
  );
}

function verdict(r: typeof videoResults.$inferSelect) {
  const video = VIDEOS.find((v) => v.id === r.video);
  if (!video) return "";
  if (r.hoursAfter < 48) return "Too early. Read again at 48 h.";
  const held = r.avgViewSeconds / video.seconds;
  if (video.kind === "long") {
    if (r.views < 100) return "Too few views to judge.";
    if (held < 0.35) return "Viewers leave early: tighten the first 30 s.";
    return "Holding reasonably. Compare click-through with the next long video.";
  }
  if (r.stayedPct === null) return "Add the “stayed to watch” figure.";
  if (r.stayedPct < 60) return "Opening still weak: change frame 1 and the first line.";
  if (held < 0.6) return "Hook works, middle sags: cut it shorter.";
  return "Working. Keep this format.";
}

const FIELDS = [
  ["hoursAfter", "Hours since posting", true],
  ["views", "Views", true],
  ["avgViewSeconds", "Avg view (seconds)", true],
  ["stayedPct", "Stayed to watch % (Shorts)", false],
  ["ctrPct", "Click-through % (long)", false],
  ["likes", "Likes", false],
  ["subs", "Subscribers gained", false],
] as const;

export default async function HomePage() {
  const rows = await db.select().from(videoResults).orderBy(desc(videoResults.createdAt)).catch(() => null);
  const input = "mt-1 w-full rounded-lg border border-white/15 bg-slate-900 px-3 py-2";

  return (
    <main className="px-5 py-10">
      <div className="mx-auto max-w-5xl space-y-12">
        <header>
          <h1 className="text-5xl font-black tracking-tight text-amber-400">PATCHED</h1>
          <p className="mt-2 text-slate-300">One Short, one long video, then we read the numbers.</p>
        </header>

        <section>
          <h2 className="text-2xl font-bold">Why Short 1 stopped</h2>
          <p className="mt-1 text-sm text-slate-400">1.1k views, 294 engaged views, 11 likes, 0 subscribers, 96% from the Shorts feed.</p>
          <ul className="mt-4 grid gap-3 sm:grid-cols-2">
            {PROBLEMS.map(([title, body]) => (
              <li key={title} className="rounded-xl border border-red-400/30 bg-red-400/5 p-4">
                <strong>{title}</strong>
                <p className="mt-1 text-sm text-slate-300">{body}</p>
              </li>
            ))}
          </ul>
          <h3 className="mt-6 font-bold">What I suggest</h3>
          <ol className="mt-2 list-decimal space-y-1 pl-5 text-slate-300">
            {SUGGESTIONS.map((s) => <li key={s}>{s}</li>)}
          </ol>
        </section>

        <section className="space-y-10">
          <h2 className="text-2xl font-bold">Ready to upload</h2>
          <VideoCard video={VIDEOS[1]} />
          <VideoCard video={VIDEOS[2]} />
        </section>

        <section>
          <h2 className="text-2xl font-bold">Results log</h2>
          <form action={addResult} className="mt-4 grid gap-3 rounded-xl border border-white/10 bg-white/5 p-4 sm:grid-cols-4">
            <label className="text-sm sm:col-span-4">
              Video
              <select name="video" className={input}>
                {VIDEOS.map((v) => <option key={v.id} value={v.id}>{v.name}</option>)}
              </select>
            </label>
            {FIELDS.map(([name, label, required]) => (
              <label key={name} className="text-sm">
                {label}
                <input name={name} required={required} inputMode="decimal" pattern="[0-9]+([.,][0-9]+)?" className={input} />
              </label>
            ))}
            <button className="self-end rounded-lg bg-amber-400 px-4 py-2 font-bold text-slate-950">Save</button>
          </form>
          {rows === null ? (
            <p className="mt-3 text-sm text-red-300">The database is unavailable. Run `npx drizzle-kit push`.</p>
          ) : rows.length === 0 ? (
            <p className="mt-3 text-sm text-slate-400">No results saved yet.</p>
          ) : (
            <ul className="mt-4 space-y-2">
              {rows.map((r) => (
                <li key={r.id} className="flex items-start justify-between gap-3 rounded-lg border border-white/10 p-3 text-sm">
                  <div>
                    <strong>{VIDEOS.find((v) => v.id === r.video)?.name ?? r.video}</strong>
                    <p className="text-slate-400">
                      {r.hoursAfter} h · {r.views} views · {r.avgViewSeconds} s avg{r.stayedPct !== null && ` · ${r.stayedPct}% stayed`}{r.ctrPct !== null && ` · ${r.ctrPct}% CTR`} · {r.likes} likes · {r.subs} subs
                    </p>
                    <p className="text-amber-300">{verdict(r)}</p>
                  </div>
                  <form action={deleteResult}>
                    <input type="hidden" name="id" value={r.id} />
                    <button className="text-slate-400 underline">Delete</button>
                  </form>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </main>
  );
}

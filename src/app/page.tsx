import { readdir, readFile } from "node:fs/promises";
import path from "node:path";
import { db } from "@/db";
import { launchSteps } from "@/db/schema";
import { setStep } from "./actions";
import { CopyButton } from "./copy-button";
import { STEPS } from "./steps";

export const dynamic = "force-dynamic";

const ROOT = path.join(process.cwd(), "channel");
const read = (file: string) => readFile(path.join(ROOT, file), "utf8").catch(() => "");

const DOCS = [
  ["Launch guide", "launch/README.md"],
  ["YouTube settings and playlists", "launch/youtube/settings.md"],
  ["Facebook and Instagram setup", "launch/meta/setup.md"],
  ["Script draft: Apollo 13", "episodes/003-apollo-13/script.md"],
  ["Script draft: Hubble", "episodes/004-hubble/script.md"],
  ["Strategy and sources", "docs/01-strategy.md"],
  ["Playbook", "docs/02-playbook.md"],
  ["Progress and next steps", "state/PROGRESS.md"],
  ["Asset licences", "assets/LICENSES.md"],
];

const ART = [
  ["youtube/avatar.png", "Profile picture (all platforms)", "aspect-square"],
  ["youtube/banner.jpg", "YouTube banner 2560×1440", "aspect-video"],
  ["youtube/watermark.png", "YouTube video watermark", "aspect-square"],
  ["meta/facebook-cover.jpg", "Facebook cover", "aspect-[1640/624]"],
];

/** Returns the fenced block that follows each "## Heading" in a markdown file. */
function blocks(md: string) {
  return [...md.matchAll(/^## (.+)\n```\n([\s\S]*?)\n```/gm)].map((m) => ({ title: m[1], body: m[2] }));
}

/** Returns each "## Heading" section of a publish package. */
function sections(md: string) {
  return md
    .split(/^## /m)
    .slice(1)
    .map((part) => {
      const [title, ...rest] = part.split("\n");
      return { title, body: rest.join("\n").replace(/\*\*/g, "").trim() };
    })
    .filter((s) => s.title !== "Files");
}

function Copyable({ title, body }: { title: string; body: string }) {
  return (
    <div className="rounded-xl border border-white/10 bg-white/5 p-4">
      <div className="flex items-center justify-between gap-3">
        <h4 className="font-semibold">{title}</h4>
        <CopyButton text={body} />
      </div>
      <p className="mt-2 whitespace-pre-wrap break-words text-sm text-slate-300">{body}</p>
    </div>
  );
}

async function loadDone() {
  try {
    const rows = await db.select().from(launchSteps);
    return new Set(rows.filter((r) => r.done).map((r) => r.id));
  } catch (error) {
    console.error("Checklist unavailable:", error);
    return null;
  }
}

export default async function HomePage() {
  const ids = (await readdir(path.join(ROOT, "episodes"))).filter((e) => /^\d{3}-/.test(e)).sort();
  const episodes = (
    await Promise.all(
      ids.map(async (id) => ({
        id,
        publish: await read(`episodes/${id}/publish.md`),
        research: await read(`episodes/${id}/research.md`),
      })),
    )
  ).filter((e) => e.publish);
  const channelText = blocks(await read("launch/youtube/channel-text.md"));
  const calendar = (await read("launch/calendar.csv")).trim().split(/\r?\n/).slice(1).map((l) => l.split(","));
  const docs = await Promise.all(DOCS.map(async ([title, file]) => ({ title, body: await read(file) })));
  const done = await loadDone();

  return (
    <main className="min-h-screen bg-[#070a14] px-5 py-10 text-slate-100">
      <div className="mx-auto max-w-5xl space-y-14">
        <header>
          <h1 className="text-5xl font-black tracking-tight text-amber-400">PATCHED</h1>
          <p className="mt-2 text-slate-300">Launch kit for YouTube, Instagram and Facebook.</p>
          <nav className="mt-4 flex flex-wrap gap-4 text-sm text-amber-300 underline">
            <a href="#checklist">Checklist</a>
            <a href="#brand">Artwork</a>
            <a href="#text">Channel text</a>
            <a href="#videos">Videos</a>
            <a href="#calendar">Calendar</a>
            <a href="#docs">Guides</a>
          </nav>
        </header>

        <section id="checklist">
          <h2 className="text-2xl font-bold">Setup checklist</h2>
          {done ? (
            <>
              <p className="mt-1 text-sm text-slate-400">{done.size} of {STEPS.length} done</p>
              <ul className="mt-4 space-y-2">
                {STEPS.map(([id, label]) => (
                  <li key={id}>
                    <form action={setStep}>
                      <input type="hidden" name="id" value={id} />
                      <input type="hidden" name="done" value={String(!done.has(id))} />
                      <button type="submit" aria-pressed={done.has(id)} className="flex w-full items-center gap-3 rounded-lg border border-white/10 bg-white/5 px-4 py-3 text-left hover:border-amber-400">
                        <span className={`grid size-5 shrink-0 place-items-center rounded border text-xs ${done.has(id) ? "border-emerald-400 bg-emerald-400 text-slate-950" : "border-slate-500"}`}>
                          {done.has(id) ? "✓" : ""}
                        </span>
                        <span className={done.has(id) ? "text-slate-500 line-through" : ""}>{label}</span>
                      </button>
                    </form>
                  </li>
                ))}
              </ul>
            </>
          ) : (
            <p className="mt-2 text-sm text-slate-400">The checklist needs the database. Run `npx drizzle-kit push`.</p>
          )}
        </section>

        <section id="brand">
          <h2 className="text-2xl font-bold">Artwork</h2>
          <div className="mt-4 grid gap-5 sm:grid-cols-2">
            {ART.map(([file, label, aspect]) => (
              <figure key={file} className="rounded-xl border border-white/10 bg-white/5 p-3">
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img src={`/kit/${file}`} alt={label} className={`${aspect} mx-auto max-h-56 max-w-full object-contain`} />
                <figcaption className="mt-3 flex justify-between gap-3 text-sm">
                  <span>{label}</span>
                  <a className="text-amber-300 underline" href={`/kit/${file}`} download>Download</a>
                </figcaption>
              </figure>
            ))}
          </div>
        </section>

        <section id="text" className="space-y-3">
          <h2 className="text-2xl font-bold">YouTube channel text</h2>
          {channelText.map((b) => <Copyable key={b.title} {...b} />)}
        </section>

        <section id="videos" className="space-y-10">
          <h2 className="text-2xl font-bold">Ready videos</h2>
          {episodes.map((ep) => (
            <article key={ep.id} className="grid gap-6 md:grid-cols-[300px_1fr]">
              <div>
                <video className="aspect-[9/16] w-full rounded-2xl bg-black" controls playsInline preload="none" poster={`/media/${ep.id}/cover.jpg`} src={`/media/${ep.id}/final.mp4`} />
                <p className="mt-3 flex gap-4 text-sm text-amber-300 underline">
                  <a href={`/media/${ep.id}/final.mp4`} download={`${ep.id}.mp4`}>Video</a>
                  <a href={`/media/${ep.id}/cover.jpg`} download={`${ep.id}-cover.jpg`}>Cover</a>
                  <a href={`/media/${ep.id}/captions.srt`} download={`${ep.id}.srt`}>Captions</a>
                </p>
              </div>
              <div className="min-w-0 space-y-3">
                <h3 className="text-xl font-bold">Episode {ep.id.slice(0, 3)}</h3>
                {sections(ep.publish).map((s) => <Copyable key={s.title} {...s} />)}
                <details className="rounded-xl border border-white/10 p-4">
                  <summary className="cursor-pointer font-semibold">Research and sources</summary>
                  <pre className="mt-3 whitespace-pre-wrap break-words text-xs text-slate-300">{ep.research}</pre>
                </details>
              </div>
            </article>
          ))}
        </section>

        <section id="calendar">
          <div className="flex items-baseline justify-between">
            <h2 className="text-2xl font-bold">30-day calendar</h2>
            <a className="text-sm text-amber-300 underline" href="/kit/calendar.csv" download>Download CSV</a>
          </div>
          <div className="mt-4 overflow-x-auto">
            <table className="w-full whitespace-nowrap text-left text-sm">
              <thead className="text-slate-400">
                <tr>{["Date", "US Eastern", "UTC", "Episode", "Topic", "Status"].map((h) => <th key={h} className="py-2 pr-4">{h}</th>)}</tr>
              </thead>
              <tbody>
                {calendar.map(([date, day, et, utc, ep, topic, status]) => (
                  <tr key={date} className="border-t border-white/10">
                    <td className="py-2 pr-4">{day} {date}</td>
                    <td className="pr-4">{et}</td>
                    <td className="pr-4">{utc}</td>
                    <td className="pr-4">{ep}</td>
                    <td className="pr-4">{topic}</td>
                    <td className={status === "ready" ? "font-bold text-emerald-400" : "text-slate-400"}>{status}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section id="docs" className="space-y-3">
          <h2 className="text-2xl font-bold">Guides</h2>
          {docs.map((d) => (
            <details key={d.title} className="rounded-xl border border-white/10 bg-white/5 p-4">
              <summary className="cursor-pointer font-semibold">{d.title}</summary>
              <pre className="mt-3 whitespace-pre-wrap break-words text-xs text-slate-300">{d.body}</pre>
            </details>
          ))}
        </section>
      </div>
    </main>
  );
}

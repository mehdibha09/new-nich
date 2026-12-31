import { readdir, readFile } from "node:fs/promises";
import path from "node:path";

export const dynamic = "force-dynamic";

const ROOT = path.join(process.cwd(), "channel");
const read = (file: string) => readFile(path.join(ROOT, file), "utf8").catch(() => "");

const DOCS = [
  ["Progress and next steps", "state/PROGRESS.md"],
  ["Strategy and sources", "docs/01-strategy.md"],
  ["Playbook", "docs/02-playbook.md"],
  ["Production system", "docs/03-production.md"],
  ["Publishing", "docs/04-publishing.md"],
  ["Topic backlog", "state/BACKLOG.md"],
  ["Lessons learned", "state/LESSONS.md"],
  ["Asset licences", "assets/LICENSES.md"],
];

function Doc({ title, body }: { title: string; body: string }) {
  return (
    <details className="rounded-xl border border-white/10 bg-white/5 p-4">
      <summary className="cursor-pointer font-semibold">{title}</summary>
      <pre className="mt-3 whitespace-pre-wrap break-words font-mono text-xs leading-relaxed text-slate-300">{body}</pre>
    </details>
  );
}

export default async function HomePage() {
  const episodes = (await readdir(path.join(ROOT, "episodes"))).filter((e) => /^\d{3}-/.test(e)).sort().reverse();
  const items = await Promise.all(
    episodes.map(async (id) => ({
      id,
      publish: await read(`episodes/${id}/publish.md`),
      research: await read(`episodes/${id}/research.md`),
      qa: await read(`episodes/${id}/qa.md`),
    })),
  );
  const docs = await Promise.all(DOCS.map(async ([title, file]) => ({ title, body: await read(file) })));

  return (
    <main className="min-h-screen bg-[#070a14] px-5 py-10 text-slate-100">
      <div className="mx-auto max-w-5xl">
        <h1 className="text-4xl font-black tracking-tight text-amber-400">PATCHED</h1>
        <p className="mt-1 text-slate-400">True stories of machines repaired when nobody could reach them. Channel studio.</p>

        {items.map((ep) => (
          <section key={ep.id} className="mt-10 grid gap-8 md:grid-cols-[320px_1fr]">
            <div>
              <video
                className="aspect-[9/16] w-full rounded-2xl bg-black"
                controls
                playsInline
                preload="metadata"
                poster={`/media/${ep.id}/cover.jpg`}
                src={`/media/${ep.id}/final.mp4`}
              />
              <p className="mt-3 flex gap-4 text-sm text-amber-300 underline">
                <a href={`/media/${ep.id}/final.mp4`} download>Video</a>
                <a href={`/media/${ep.id}/cover.jpg`} download>Cover</a>
                <a href={`/media/${ep.id}/captions.srt`} download>Captions</a>
              </p>
            </div>
            <div className="min-w-0 space-y-3">
              <h2 className="text-xl font-bold">Episode {ep.id}</h2>
              <p className="text-sm text-slate-400">Rendered, not yet published.</p>
              <Doc title="Title, description, hashtags" body={ep.publish} />
              <Doc title="Research and sources" body={ep.research} />
              <Doc title="Quality check report" body={ep.qa} />
            </div>
          </section>
        ))}

        <section className="mt-12 space-y-3">
          <h2 className="text-xl font-bold">Channel documents</h2>
          {docs.map((d) => (
            <Doc key={d.title} {...d} />
          ))}
        </section>
      </div>
    </main>
  );
}

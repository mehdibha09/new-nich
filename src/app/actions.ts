"use server";

import { eq } from "drizzle-orm";
import { revalidatePath } from "next/cache";
import { db } from "@/db";
import { videoResults } from "@/db/schema";
import { VIDEOS } from "./videos";

function num(form: FormData, key: string, max: number) {
  const raw = String(form.get(key) ?? "").trim().replace(",", ".");
  if (!raw) return null;
  const n = Number(raw);
  return Number.isFinite(n) && n >= 0 && n <= max ? n : null;
}

export async function addResult(form: FormData) {
  const video = VIDEOS.find((v) => v.id === form.get("video"));
  const hoursAfter = num(form, "hoursAfter", 100000);
  const views = num(form, "views", 2e9);
  const avg = num(form, "avgViewSeconds", 36000);
  if (!video || hoursAfter === null || views === null || avg === null) return;
  await db.insert(videoResults).values({
    video: video.id,
    hoursAfter: Math.round(hoursAfter),
    views: Math.round(views),
    stayedPct: video.kind === "short" ? num(form, "stayedPct", 100) : null,
    ctrPct: video.kind === "long" ? num(form, "ctrPct", 100) : null,
    avgViewSeconds: Math.round(avg),
    likes: Math.round(num(form, "likes", 2e9) ?? 0),
    subs: Math.round(num(form, "subs", 2e9) ?? 0),
  });
  revalidatePath("/");
}

export async function deleteResult(form: FormData) {
  const id = Number(form.get("id"));
  if (!Number.isInteger(id) || id < 1) return;
  await db.delete(videoResults).where(eq(videoResults.id, id));
  revalidatePath("/");
}

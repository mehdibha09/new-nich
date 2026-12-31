"use server";

import { revalidatePath } from "next/cache";
import { db } from "@/db";
import { launchSteps } from "@/db/schema";
import { STEPS } from "./steps";

export async function setStep(formData: FormData) {
  const id = String(formData.get("id"));
  if (!STEPS.some(([step]) => step === id)) return;
  const done = formData.get("done") === "true";
  await db
    .insert(launchSteps)
    .values({ id, done })
    .onConflictDoUpdate({ target: launchSteps.id, set: { done, updatedAt: new Date() } });
  revalidatePath("/");
}

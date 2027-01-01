import { integer, pgTable, real, serial, text, timestamp } from "drizzle-orm/pg-core";

/** One reading of a published video's YouTube Studio numbers. */
export const videoResults = pgTable("video_results", {
  id: serial("id").primaryKey(),
  video: text("video").notNull(),
  hoursAfter: integer("hours_after").notNull(),
  views: integer("views").notNull(),
  stayedPct: real("stayed_pct"),
  ctrPct: real("ctr_pct"),
  avgViewSeconds: integer("avg_view_seconds").notNull(),
  likes: integer("likes").notNull(),
  subs: integer("subs").notNull(),
  createdAt: timestamp("created_at").notNull().defaultNow(),
});

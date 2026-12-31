import { boolean, pgTable, text, timestamp } from "drizzle-orm/pg-core";

/** Which launch checklist steps the owner has ticked. */
export const launchSteps = pgTable("launch_steps", {
  id: text("id").primaryKey(),
  done: boolean("done").notNull().default(false),
  updatedAt: timestamp("updated_at", { withTimezone: true }).notNull().defaultNow(),
});

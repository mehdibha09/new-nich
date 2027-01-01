# PATCHED

True stories of machines repaired when nobody could reach them.

**Ready to upload**
- Short: [Apollo 13](channel/episodes/003-apollo-13/final.mp4) · [text](channel/episodes/003-apollo-13/publish.md)
- Long: v2 **draft in review** under [Releases](../../releases) ([review](channel/episodes/L01-voyager-full/REVIEW.md)). Old v1, 5:25: [Voyager 1](channel/episodes/L01-voyager-full/final.mp4) · [text](channel/episodes/L01-voyager-full/publish.md)

**Rule:** make no further video until these results are read. See [progress](channel/state/PROGRESS.md).

Build a video: `bash channel/pipeline/setup.sh`, then `python3 channel/pipeline/story.py channel/episodes/<id>`.

`src/` is the studio page (videos and results log): `npm install`, set `DATABASE_URL`, `npx drizzle-kit push`, `npm run build && npm start`.

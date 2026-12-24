import { findFacts, findMedia, streamLesson, LessonParser } from "../lumi/src/agent/explain";
(async () => {
  for (const t of (process.env.TOPICS || "").split(";")) {
    const f = await findFacts(t).catch(() => undefined);
    const t0 = Date.now();
    const l = await streamLesson(8080, t, f?.extract, new LessonParser(() => {}), new AbortController().signal);
    const m: any = await findMedia(f?.title ?? t).catch((e) => ({ err: String(e) }));
    await new Promise((r) => setTimeout(r, 6000)); console.log(`\n## ${t} (${f?.title ?? "no article"}) ${((Date.now() - t0) / 1000).toFixed(1)}s\n${l.title} [${l.kind}]`);
    for (const s of l.steps) console.log(`- ${s.icon} ${s.label} :: ${s.say}`);
    console.log(`SO ${l.wrap}\nphoto ${m.photo?.page}\nclip ${m.clip?.page}`);
  }
})();

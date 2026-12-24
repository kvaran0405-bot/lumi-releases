// Wikipedia asks scripts to go slowly and say what they are.
const plainFetch = globalThis.fetch;
globalThis.fetch = (async (u: any, o: any = {}) => {
  if (/127\.0\.0\.1/.test(String(u))) return plainFetch(u, o);
  for (let i = 0; i < 6; i++) { await new Promise((r) => setTimeout(r, 1200)); const r = await plainFetch(u, { ...o, signal: undefined, headers: { "User-Agent": "lesson-lab/1.0 (offline test)" } }); if (r.status !== 429) return r; await new Promise((z) => setTimeout(z, 1000 * Math.min(20, Number(r.headers.get("retry-after") || 5)))); }
  return plainFetch(u, o);
}) as any;
// Asks Lumi's real local brain the prompts the app sends, and prints raw answers.
import { pageText, groundFacts, leansOn, findFacts, lessonMedia, topicOf, streamLesson, LessonParser } from "../lumi/src/agent/explain";
import { fixMessages, checkedFix, askSystem, askUser, isWorldQuestion, plainAnswer, withFacts } from "../lumi/src/brain/prompt";
import { parseCompare, travelTopics, SHORTEN_SYSTEM, shortenPrompt, checkedPhrase } from "../lumi/src/agent/compare";
import { parseTrip, planFacts, TRIP_SYSTEM, tripPrompt, TripParser, missingSlots } from "../lumi/src/agent/trip";
import { unbacked, bestSentences, mixedUp, saysAbout } from "../lumi/src/agent/honest";
import { honestExtras, EXTRAS_SYSTEM, extrasPrompt, parseExtras } from "../lumi/src/agent/lessondoc";
import { chat } from "../lumi/src/brain/llm";
const say = (system: string, content: any, maxTokens: number, temperature: number) => chat({ port: 8080, maxTokens, temperature, messages: [{ role: "system", content: system }, ...(Array.isArray(content) ? content : [{ role: "user", content }])] as any });
const voy = async (p: string) => { const r: any = await (await fetch(`https://en.wikivoyage.org/w/api.php?action=query&format=json&prop=extracts&explaintext=1&exsectionformat=wiki&redirects=1&titles=${encodeURIComponent(p)}`)).json(); const x: any = Object.values(r.query.pages)[0]; return x.extract as string; };
(async () => {
  for (const line of (process.env.TOPICS || "").split(";").map((s) => s.trim()).filter(Boolean)) {
    const [kind, ...rest] = line.split(":"); const q = rest.join(":").trim(); const t0 = Date.now();
    console.log(`\n## ${line}`);
    try {
      if (kind === "ask") {
        const f = isWorldQuestion(q) ? await groundFacts(q) : [];
        console.log("facts:", f.map((x) => x.title).join(" | ") || "none");
        const a = plainAnswer(await say(askSystem("Lumi"), f.length ? withFacts(q, f) : askUser(q, null), 140, f.length ? 0.2 : 0.6));
        console.log(a, "\n   source:", leansOn(a, q, f), "| mixed up:", f.length ? mixedUp(a, q, ...f.map((x) => `${x.title}. ${x.text}`)).join(", ") || "nothing" : "-", "| page's own:", f.length ? bestSentences(f[0].text, q, 260) : "", saysAbout(f.length ? bestSentences(f[0].text, q, 260) : "", q), "| invented:", f.length ? unbacked(a, q, ...f.map((x) => `${x.title} ${x.text}`)).join(", ") || "nothing" : "not checked");
      } else if (kind === "pics") {
        const t = topicOf(q), f = await findFacts(t).catch(() => undefined), m: any = await lessonMedia(t, f?.title).catch(() => ({}));
        console.log("PAGE:", t, ">", f?.title ?? "none"); for (const p of m.photos ?? []) console.log("PHOTO:", p.about.slice(0, 110)); for (const c of m.clips ?? []) console.log("CLIP:", decodeURIComponent(c.url.split("/").pop()).slice(0, 110)); if (!m.clips?.length) console.log("CLIP: none");
      } else if (kind === "fix") {
        const r = await chat({ port: 8080, maxTokens: 120, temperature: 0.1, messages: fixMessages(q) as any }); console.log("FIXED:", checkedFix(q, r) || `(refused) ${r}`);
      } else if (kind === "compare") {
        const c = parseCompare(q)!; const topics = travelTopics(await voy(c.a), await voy(c.b));
        for (const t of topics) for (const [place, text] of [[c.a, t.a], [c.b, t.b]] as const) {
          const raw = await say(SHORTEN_SYSTEM, shortenPrompt(place, t.label, text), 26, 0.1);
          console.log(`  ${t.label} | ${place}: ${checkedPhrase(raw, place, text, t.label)}   [raw: ${raw.trim()}]`);
        }
      } else if (kind === "trip") {
        const t = parseTrip(q)!; const f = planFacts(await voy(t.place)); const p = new TripParser(() => {}, `${f}\n${t.place}`);
        const raw = await say(TRIP_SYSTEM, tripPrompt(t, f), 140 + t.days * 120, 0.4); p.push(raw + "\n"); console.log(raw); const miss = missingSlots(p.p, t.days); console.log("   missing:", miss.join(", ") || "none");
        if (miss.length) { const more = await say(TRIP_SYSTEM, [{ role: "user", content: tripPrompt(t, f) }, { role: "assistant", content: p.p.slots.map((s) => `DAY: ${s.day} | ${s.part} | ${s.icon || "📍"} | ${s.text}`).join("\n") }, { role: "user", content: `The plan is not finished. Write only these lines, with other places than before:\n${miss.map((m) => `${m} | <one emoji> | <what to do, max 12 words>`).join("\n")}` }], 40 + miss.length * 45, 0.4); p.push(more + "\n"); console.log("MORE", more, "\n   still missing:", missingSlots(p.p, t.days).length); }
        for (const s of p.p.slots) console.log("  =", s.day, s.part, s.text);
      } else if (kind === "word") {
        const f0 = await findFacts(q); const art = f0 ? await pageText(f0.title) : ""; const f = f0 && { ...f0, extract: `${f0.extract} ${bestSentences(art, q + " advantage disadvantage benefit risk limit problem danger important", 700)}` }; const l = await streamLesson(8080, q, f0?.extract, new LessonParser(() => {}), new AbortController().signal);
        console.log(JSON.stringify(l)); const raw = await say(EXTRAS_SYSTEM, extrasPrompt(l, q, f?.extract), 220, 0.3); console.log(raw, "\n", JSON.stringify(honestExtras(parseExtras(raw), art || f?.extract || "", f?.title ?? q)));
      }
    } catch (e) { console.log("ERR", e); }
    console.log(`   ${((Date.now() - t0) / 1000).toFixed(1)}s`);
  }
})();

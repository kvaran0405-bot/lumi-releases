// Which freely licensed real videos does Wikimedia Commons have for each subject?
const qs = (process.env.Q || "").split(";").map((s) => s.trim()).filter(Boolean);
for (const q of qs) {
  const u = `https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=20&gsrsearch=${encodeURIComponent(`filetype:video ${q}`)}&prop=videoinfo&viprop=url|mime|size`;
  let r, s;
  for (let i = 0; i < 4; i++) { r = await fetch(u, { headers: { "User-Agent": "LumiLab/1.0 (open source test)" } }); s = r.status; var j = r.ok ? await r.json() : null; if (j && !j.error) break; console.log('  retry', q, s, j?.error?.code ?? ''); await new Promise((f) => setTimeout(f, 4000 * (i + 1))); }
  console.log(`## ${q} [${s}]`); for (const p of Object.values(j?.query?.pages ?? {}).sort((a, b) => a.index - b.index).slice(0, 7)) console.log("  ", p.title.replace("File:", "").slice(0, 90), "|", p.videoinfo?.[0]?.width, Math.round(p.videoinfo?.[0]?.duration ?? 0) + "s");
  await new Promise((f) => setTimeout(f, 600));
}

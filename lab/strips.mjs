// Looks at the hand-picked clips: does each file exist, is it free, and what does it show?
import { execFileSync as x } from "node:child_process"; import fs from "node:fs";
const H = { headers: { "User-Agent": "LumiLab/1.0 (open source test)" } }, nap = (ms) => new Promise((f) => setTimeout(f, ms));
const get = async (u) => { for (let i = 0; i < 5; i++) { const r = await fetch(u, H); const j = r.ok ? await r.json() : null; if (j && !j.error) return j; await nap(1500 * (i + 1)); } return null; };
fs.mkdirSync("strips", { recursive: true });
for (const c of fs.readFileSync("lab/cats.txt", "utf8").split("\n").filter(Boolean)) {
  const j = await get(`https://commons.wikimedia.org/w/api.php?action=query&format=json&list=categorymembers&cmtype=file|subcat&cmlimit=40&cmtitle=${encodeURIComponent("Category:Videos of " + c)}`);
  console.log(`## ${c}:`, (j?.query?.categorymembers ?? []).map((m) => m.title.replace("File:", "")).slice(0, 25).join(" ; ").slice(0, 1500) || "none");
}
const titles = fs.readFileSync("lab/clips.txt", "utf8").split("\n").map((s) => s.trim()).filter(Boolean); let n = 0;
for (let i = 0; i < titles.length; i += 20) {
  const j = await get(`https://commons.wikimedia.org/w/api.php?action=query&format=json&titles=${encodeURIComponent(titles.slice(i, i + 20).map((t) => "File:" + t).join("|"))}&prop=videoinfo&viprop=url|mime|size|extmetadata|derivatives&viextmetadatafilter=LicenseShortName`);
  for (const p of Object.values(j?.query?.pages ?? {})) {
    const v = p.videoinfo?.[0]; if (!v) { console.log("MISSING", p.title); continue; }
    const d = (v.derivatives ?? []).filter((q) => /\.webm$/.test(q.src) && q.height >= 240 && q.height <= 720).sort((a, b) => Math.abs(a.height - 480) - Math.abs(b.height - 480))[0]?.src ?? v.url;
    const f = `strips/${String(++n).padStart(2, "0")}.jpg`, D = v.duration || 10;
    try { let r; for (let k = 0; k < 5; k++) { r = await fetch(d, { headers: { ...H.headers, Range: "bytes=0-12000000" } }); if (r.ok) break; await nap(6000 * (k + 1)); } if (!r.ok) throw new Error("HTTP " + r.status); const b = Buffer.from(await r.arrayBuffer()); fs.writeFileSync("v.webm", b);
      x("ffmpeg", ["-v", "error", "-y", "-i", "v.webm", "-vf", `fps=${5 / Math.min(D, 900)},scale=300:170:force_original_aspect_ratio=decrease,pad=300:170:(ow-iw)/2:(oh-ih)/2,tile=5x1`, "-frames:v", "1", f]); } catch (e) { console.log("ERR", String(e).slice(0, 100)); }
    console.log(f, "|", p.title.slice(5), "|", Math.round(D) + "s", v.extmetadata?.LicenseShortName?.value, Math.round(v.size / 1e6) + "MB", d === v.url ? "ORIGINAL" : ""); await nap(2500);
  }
}

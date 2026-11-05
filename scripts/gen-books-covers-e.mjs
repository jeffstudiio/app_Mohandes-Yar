// MAHENDESYAR V2 — covers for the 2 new special books (E1 structural-calc-guide, E3 damper-guide)
// Same visual family as book-01..07 (see gen-books-covers.mjs): dark ink base, teal-green grade.
import ZAI from "z-ai-web-dev-sdk";
import sharp from "sharp";
import fs from "fs";
import path from "path";

const OUT_DIR = "public/special-books";
const RAW_DIR = "scripts/books-raw";
fs.mkdirSync(OUT_DIR, { recursive: true });
fs.mkdirSync(RAW_DIR, { recursive: true });

const FAMILY =
  "Dark cinematic editorial photograph, deep charcoal-black ink background, dramatic low-key directional rim light from one side, subtle muted teal-green color grade, desaturated moody tones, fine film grain, premium engineering technical atmosphere, shallow depth of field, minimalist composition with generous dark negative space in the upper third, high detail, photorealistic. No text, no letters, no numbers, no watermark, no people, no faces, no logo, no cartoon.";

const BOOKS = {
  8: "structural engineering calculation desk: hand-drawn bending moment diagrams on graph paper, section property tables, a scientific calculator and a small steel I-beam cross-section model on a dark drafting table, structural design calculation atmosphere",
  9: "seismic protection devices: cylindrical viscous dampers and laminated rubber seismic base isolator bearings arranged in an engineering laboratory, faint structural blueprint on the wall behind, earthquake engineering atmosphere",
};

async function genOne(zai, m) {
  const outWebp = path.join(OUT_DIR, `book-${String(m).padStart(2, "0")}.webp`);
  if (fs.existsSync(outWebp) && fs.statSync(outWebp).size > 8000) {
    console.log(`= book ${m}: exists, skip`);
    return true;
  }
  const prompt = `${BOOKS[m]}, ${FAMILY}`;
  const res = await zai.images.generations.create({ prompt, size: "864x1152" });
  const b64 = res?.data?.[0]?.base64;
  if (!b64) throw new Error("empty base64");
  const buf = Buffer.from(b64, "base64");
  fs.writeFileSync(path.join(RAW_DIR, `book-${String(m).padStart(2, "0")}.png`), buf);
  await sharp(buf)
    .resize(648, 864, { fit: "cover" })
    .modulate({ saturation: 0.82, brightness: 0.94 })
    .webp({ quality: 74 })
    .toFile(outWebp);
  console.log(`✓ book ${m} → ${Math.round(fs.statSync(outWebp).size / 1024)}KB`);
  return true;
}

const zai = await ZAI.create();
for (const m of [8, 9]) {
  for (let a = 1; a <= 2; a++) {
    try {
      await genOne(zai, m);
      break;
    } catch (e) {
      console.error(`✗ book ${m} (attempt ${a}): ${e.message}`);
    }
  }
}

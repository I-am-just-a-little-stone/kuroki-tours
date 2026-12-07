import fs from "node:fs";
import sharp from "sharp";

const [, , input, output, width = "1200", background = ""] = process.argv;
if (!input || !output) {
  console.error("usage: node render_svg.mjs <input.svg> <output.png> [width] [background]");
  process.exit(1);
}

let pipeline = sharp(fs.readFileSync(input), { density: 300 }).resize({
  width: Number(width),
  fit: "inside",
});

if (background) {
  pipeline = pipeline.flatten({ background });
}

await pipeline.png().toFile(output);
console.log("rendered", output);

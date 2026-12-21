import { build } from "esbuild";

await build({
  entryPoints: ["src/guida-tv-card.ts"],
  bundle: true,
  format: "esm",
  target: "es2022",
  minify: true,
  legalComments: "none",
  outfile: "../dist/guida-tv-card.js",
});

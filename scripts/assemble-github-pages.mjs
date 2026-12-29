import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { dirname, join, relative } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const outDir = join(root, "frontend", "out");
const docsDir = join(root, "docs");
const preserve = new Set([
  ".nojekyll",
  "404.html",
  "static-api.js",
  "py-backend-worker.js",
  "backend_bridge.py",
  "backend-src.zip",
  "pyodide",
  "wheels",
]);

if (!existsSync(outDir)) {
  throw new Error("frontend/out is missing. Run STATIC_EXPORT=1 npm run build in frontend first.");
}

const preserved404 = existsSync(join(docsDir, "404.html")) ? readFileSync(join(docsDir, "404.html")) : null;

for (const name of readdirSync(docsDir)) {
  if (preserve.has(name)) continue;
  rmSync(join(docsDir, name), { recursive: true, force: true });
}

cpSync(outDir, docsDir, { recursive: true });

if (preserved404) {
  writeFileSync(join(docsDir, "404.html"), preserved404);
}

function walk(dir) {
  for (const name of readdirSync(dir)) {
    const path = join(dir, name);
    if (statSync(path).isDirectory()) walk(path);
    else if (name.endsWith(".html") && path !== join(docsDir, "404.html")) injectStaticApi(path);
  }
}

function injectStaticApi(filePath) {
  let html = readFileSync(filePath, "utf8");
  html = html.replace(/<script src="(?:\.\.\/)*\.?\/?static-api\.js"><\/script>/g, "");
  const rel = relative(docsDir, dirname(filePath));
  const depth = rel === "" ? 0 : rel.split(/[\\/]/).length;
  const src = `${depth === 0 ? "./" : "../".repeat(depth)}static-api.js`;
  const tag = `<script src="${src}"></script>`;
  const next = html.includes("<head>") ? html.replace("<head>", `<head>${tag}`) : html.replace("</head>", `${tag}</head>`);
  writeFileSync(filePath, next);
}

walk(docsDir);

if (!existsSync(join(docsDir, ".nojekyll"))) {
  writeFileSync(join(docsDir, ".nojekyll"), "");
}

mkdirSync(docsDir, { recursive: true });
console.log("Assembled GitHub Pages demo in docs/ with base path /dukaanflow");

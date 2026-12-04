"""Build only public TMTC assets for Cloudflare Pages; retain existing HTML URLs."""
from pathlib import Path
import json
import shutil

root = Path(__file__).resolve().parents[1]
out = root / "public"
if out.exists():
    shutil.rmtree(out)
out.mkdir()
for name in ("index.html", "about.html", "contact.html", "episodes.html", "privacy.html",
             "robots.txt", "sitemap.xml", "styles.css"):
    shutil.copy2(root / name, out / name)
for name in ("assets", "episodes"):
    shutil.copytree(root / name, out / name)
# The staging host must not contaminate production visitor metrics.
analytics = out / "assets/js/analytics.js"
source = analytics.read_text(encoding="utf-8")
analytics.write_text('if (["tellmethecrime.com", "www.tellmethecrime.com"].includes(location.hostname)) {\n' + source + '\n}\n', encoding="utf-8")

# Pages serves extensionless HTML routes by default. Fetch the corresponding
# asset internally, rather than redirect the visitor away from a legacy URL.
pages = sorted("/" + p.relative_to(out).as_posix() for p in out.rglob("*.html"))
worker = r"""
const htmlPaths = new Set(__HTML_PATHS__);
const liveHosts = new Set(["tellmethecrime.com", "www.tellmethecrime.com"]);
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const path = url.pathname;
    if (request.method !== "GET" && request.method !== "HEAD") {
      return new Response("Method not allowed", { status: 405, headers: { Allow: "GET, HEAD" } });
    }
    if (path !== "/" && !path.endsWith(".html") && htmlPaths.has(path + ".html")) {
      url.pathname = path + ".html";
      return Response.redirect(url.toString(), 308);
    }
    const asset = new URL(url);
    if (htmlPaths.has(path)) {
      asset.pathname = path === "/index.html" ? "/" : path.slice(0, -5);
    }
    const response = await env.ASSETS.fetch(new Request(asset.toString(), request));
    const headers = new Headers(response.headers);
    if (!liveHosts.has(url.hostname)) headers.set("X-Robots-Tag", "noindex");
    return new Response(response.body, {status: response.status, statusText: response.statusText, headers});
  }
};
"""
(out / "_worker.js").write_text(worker.replace("__HTML_PATHS__", json.dumps(pages)), encoding="utf-8")
(out / "404.html").write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Page not found | Tell Me The Crime</title><meta name="robots" content="noindex"></head><body><h1>Page not found</h1><p><a href="/">Return to Tell Me The Crime</a></p></body></html>', encoding="utf-8")
# Additional header protection when the asset path is served without the Worker.
(out / "_headers").write_text("https://tellmethecrime.pages.dev/*\n  X-Robots-Tag: noindex\nhttps://*.tellmethecrime.pages.dev/*\n  X-Robots-Tag: noindex\n", encoding="utf-8")
print(f"Prepared {len(pages)} public HTML routes with legacy URL compatibility.")

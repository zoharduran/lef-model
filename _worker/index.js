// Serves the home page for "/" (html_handling "none" does not map "/" to index.html).
// Audio files (/audio/*) are served with HTTP Range support, so a player can pause,
// resume and jump to the middle of an episode instead of starting over.
// Every other path is served directly from the static assets, unchanged.
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/") {
      url.pathname = "/index.html";
      return env.ASSETS.fetch(new Request(url, request));
    }
    if (url.pathname.startsWith("/audio/")) {
      return serveAudio(request, env);
    }
    return env.ASSETS.fetch(request);
  },
};

async function serveAudio(request, env) {
  // Ask the asset store for the whole file (no Range), then cut the requested part.
  const plain = new Request(request.url, { method: "GET" });
  const res = await env.ASSETS.fetch(plain);
  if (!res.ok) return res;
  const body = await res.arrayBuffer();
  const size = body.byteLength;
  const headers = new Headers(res.headers);
  headers.set("Accept-Ranges", "bytes");
  headers.set("Content-Type", "audio/mpeg");
  headers.set("Cache-Control", "public, max-age=86400");
  const range = request.headers.get("Range");
  const m = range && /^bytes=(\d*)-(\d*)$/.exec(range.trim());
  if (!m || (m[1] === "" && m[2] === "")) {
    headers.set("Content-Length", String(size));
    return new Response(request.method === "HEAD" ? null : body, { status: 200, headers });
  }
  let start, end;
  if (m[1] === "") { // suffix range: last N bytes
    const n = Math.min(parseInt(m[2], 10), size);
    start = size - n; end = size - 1;
  } else {
    start = parseInt(m[1], 10);
    end = m[2] === "" ? size - 1 : Math.min(parseInt(m[2], 10), size - 1);
  }
  if (start >= size || start > end) {
    headers.set("Content-Range", `bytes */${size}`);
    headers.delete("Content-Length");
    return new Response(null, { status: 416, headers });
  }
  headers.set("Content-Range", `bytes ${start}-${end}/${size}`);
  headers.set("Content-Length", String(end - start + 1));
  return new Response(request.method === "HEAD" ? null : body.slice(start, end + 1), { status: 206, headers });
}

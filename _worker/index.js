// Serves the home page for "/" (html_handling "none" does not map "/" to index.html).
// Every other path is served directly from the static assets, unchanged.
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/") {
      url.pathname = "/index.html";
      return env.ASSETS.fetch(new Request(url, request));
    }
    return env.ASSETS.fetch(request);
  },
};

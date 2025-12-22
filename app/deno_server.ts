import { serve } from "std/http/server.ts";
import { contentType } from "std/media_types/mod.ts";
import { fromFileUrl, join, normalize } from "std/path/mod.ts";
import { SERVER_GATE, SERVER_PATH } from "./config.ts";

const staticRoot = fromFileUrl(new URL("./static/", import.meta.url));
const port = SERVER_GATE;
const hostname = SERVER_PATH;

function safeFilePath(urlPath: string): string | null {
  const decoded = decodeURIComponent(urlPath);
  const cleaned = decoded.replace(/^\/+/, "");
  const fullPath = normalize(join(staticRoot, cleaned));
  if (!fullPath.startsWith(staticRoot)) {
    return null;
  }
  return fullPath;
}

async function serveStatic(url: URL): Promise<Response | null> {
  const path = safeFilePath(url.pathname);
  if (!path) return new Response("Bad path", { status: 400 });

  try {
    const stat = await Deno.stat(path);
    const filePath = stat.isDirectory ? join(path, "index.html") : path;
    const file = await Deno.readFile(filePath);
    const type = contentType(filePath) ?? "application/octet-stream";
    return new Response(file, { headers: { "content-type": type } });
  } catch (err) {
    if (err instanceof Deno.errors.NotFound) return null;
    return new Response("Error reading file", { status: 500 });
  }
}

console.log(`Deno dev server listening on http://${hostname}:${port}`);

serve(
  async (req) => {
    const url = new URL(req.url);
    if (url.pathname === "/health") {
      return new Response(JSON.stringify({ ok: true }), {
        headers: { "content-type": "application/json" },
      });
    }

    const staticResp = await serveStatic(url);
    if (staticResp) return staticResp;

    return new Response("Not Found", { status: 404 });
  },
  { port, hostname },
);

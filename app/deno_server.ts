import { serve } from "std/http/server.ts";
import { contentType } from "std/media_types/mod.ts";
import { fromFileUrl, join, normalize } from "std/path/mod.ts";
import { SERVER_GATE, SERVER_PATH } from "./config.ts";

const staticRoot = fromFileUrl(new URL("./static/", import.meta.url));
const port = SERVER_GATE;
const hostname = SERVER_PATH;
const flaskHost = Deno.env.get("FLASK_HOST") ?? "127.0.0.1";
const flaskPort = Number(Deno.env.get("FLASK_PORT") ?? "5000");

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
    const filePath = stat.isDirectory ? join(path, "layout.html") : path;
    const file = await Deno.readFile(filePath);
    const type = contentType(filePath) ?? "application/octet-stream";
    return new Response(file, { headers: { "content-type": type } });
  } catch (err) {
    if (err instanceof Deno.errors.NotFound) return null;
    return new Response("Error reading file", { status: 500 });
  }
}

console.log(`Deno dev server listening on http://${hostname}:${port}`);
console.log(`Proxying dynamic routes to http://${flaskHost}:${flaskPort}`);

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

    const upgrade = req.headers.get("upgrade");
    if (upgrade && upgrade.toLowerCase() === "websocket") {
      const { socket, response } = Deno.upgradeWebSocket(req);
      const wsUrl = new URL(req.url);
      wsUrl.protocol = "ws:";
      wsUrl.hostname = flaskHost;
      wsUrl.port = String(flaskPort);
      const backend = new WebSocket(wsUrl.toString());

      const forward = (from: WebSocket, to: WebSocket) => {
        from.addEventListener("message", (event) => {
          if (to.readyState === WebSocket.OPEN) {
            to.send(event.data);
          }
        });
      };

      backend.addEventListener("open", () => forward(socket, backend));
      socket.addEventListener("open", () => forward(backend, socket));

      const closePair = () => {
        try {
          socket.close();
        } catch {
          // ignore
        }
        try {
          backend.close();
        } catch {
          // ignore
        }
      };

      backend.addEventListener("close", closePair);
      backend.addEventListener("error", closePair);
      socket.addEventListener("close", closePair);
      socket.addEventListener("error", closePair);

      return response;
    }

    const proxyUrl = new URL(req.url);
    proxyUrl.hostname = flaskHost;
    proxyUrl.port = String(flaskPort);

    const proxyReq = new Request(proxyUrl, {
      method: req.method,
      headers: req.headers,
      body: req.body,
      redirect: "manual",
    });

    return fetch(proxyReq);
  },
  { port, hostname },
);

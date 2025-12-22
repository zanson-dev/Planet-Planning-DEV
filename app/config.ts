export const SERVER_PATH = Deno.env.get("SERVER_PATH") ?? "127.0.0.1";
export const SERVER_GATE = Number(Deno.env.get("SERVER_GATE") ?? "8000");


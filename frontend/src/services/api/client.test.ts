import { createServer, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { afterAll, beforeAll, describe, expect, it, vi } from "vitest";

const store = new Map<string, string>();
vi.stubGlobal("sessionStorage", {
  getItem: (k: string) => store.get(k) ?? null,
  setItem: (k: string, v: string) => void store.set(k, v),
  removeItem: (k: string) => void store.delete(k),
});

let server: Server;
let refreshCalls = 0;
let generation = 1;
const currentAccess = () => `access-${generation}`;
const currentRefresh = () => `refresh-${generation}`;

beforeAll(async () => {
  server = createServer((req, res) => {
    let body = "";
    req.on("data", (c) => (body += c));
    req.on("end", () => {
      res.setHeader("Content-Type", "application/json");
      if (req.url === "/api/v1/auth/refresh") {
        refreshCalls++;
        const sent = JSON.parse(body || "{}").refreshToken;
        if (sent !== currentRefresh()) { res.statusCode = 401; res.end("{}"); return; }
        generation++;
        res.end(JSON.stringify({ accessToken: currentAccess(), refreshToken: currentRefresh(), user: { id: "1" } }));
        return;
      }
      if (req.url === "/api/v1/users/me") {
        if (req.headers.authorization !== `Bearer ${currentAccess()}`) { res.statusCode = 401; res.end("{}"); return; }
        res.end(JSON.stringify({ ok: true }));
        return;
      }
      res.statusCode = 404; res.end("{}");
    });
  });
  await new Promise<void>((r) => server.listen(0, r));
  vi.stubEnv("VITE_API_BASE_URL", `http://127.0.0.1:${(server.address() as AddressInfo).port}/api/v1`);
});
afterAll(() => server.close());

describe("api client token refresh", () => {
  it("refreshes once for parallel expired requests and retries them all", async () => {
    const { apiClient } = await import("./client");
    const { tokenStore } = await import("@/services/auth/tokenStore");
    tokenStore.setTokens("expired-access", currentRefresh());
    refreshCalls = 0;

    const results = await Promise.all([apiClient.get("/users/me"), apiClient.get("/users/me"), apiClient.get("/users/me")]);

    expect(results.map((r) => r.status)).toEqual([200, 200, 200]);
    expect(refreshCalls).toBe(1);
    expect(tokenStore.getRefreshToken()).toBe(currentRefresh());
  });

  it("signs out when the refresh token is rejected", async () => {
    const { apiClient, setAuthFailureHandler } = await import("./client");
    const { tokenStore } = await import("@/services/auth/tokenStore");
    const onFailure = vi.fn();
    setAuthFailureHandler(onFailure);
    tokenStore.setTokens("expired-access", "refresh-stale");

    await expect(apiClient.get("/users/me")).rejects.toThrow();

    expect(onFailure).toHaveBeenCalledOnce();
    expect(tokenStore.getAccessToken()).toBeNull();
    expect(tokenStore.getRefreshToken()).toBeNull();
  });
});
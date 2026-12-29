const REFRESH_TOKEN_KEY = "tla.refreshToken";

// The access token lives only in memory, so a page reload drops it and the refresh token restores the session.
let accessToken: string | null = null;

export const tokenStore = {
  getAccessToken(): string | null {
    return accessToken;
  },

  getRefreshToken(): string | null {
    try {
      return sessionStorage.getItem(REFRESH_TOKEN_KEY);
    } catch {
      return null;
    }
  },

  setTokens(access: string, refresh: string): void {
    accessToken = access;
    try {
      sessionStorage.setItem(REFRESH_TOKEN_KEY, refresh);
    } catch {
      // Storage is unavailable (private mode, blocked): the session simply ends on reload.
    }
  },

  clear(): void {
    accessToken = null;
    try {
      sessionStorage.removeItem(REFRESH_TOKEN_KEY);
    } catch {
      // Nothing to clear.
    }
  },
};
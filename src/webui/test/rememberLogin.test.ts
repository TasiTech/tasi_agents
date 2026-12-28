import { afterEach, describe, expect, it, vi } from "vitest";
import { readSavedPassword, requestPasswordSave } from "../src/utils/rememberLogin";

afterEach(() => vi.unstubAllGlobals());

function browser(credential: object | null, secure = true) {
  const get = vi.fn().mockResolvedValue(credential);
  const store = vi.fn().mockResolvedValue(undefined);
  class PasswordCredential {
    readonly type = "password";
    constructor(readonly data: { id: string; password: string }) {}
  }
  vi.stubGlobal("window", { isSecureContext: secure, PasswordCredential });
  vi.stubGlobal("navigator", { credentials: { get, store } });
  return { get, store };
}

describe("remembered login", () => {
  it("stores credentials through the browser and restores the same account", async () => {
    const { get, store } = browser({ id: "alice", type: "password", password: "test-fixture" });
    const { signal } = new AbortController();

    await requestPasswordSave("alice", "test-fixture");
    expect(store).toHaveBeenCalledWith(expect.objectContaining({
      data: { id: "alice", password: "test-fixture" },
    }));
    expect(await readSavedPassword("alice", signal)).toBe("test-fixture");
    expect(get).toHaveBeenCalledWith({ password: true, mediation: "silent", signal });
  });

  it("skips passwords for other accounts and requests interrupted by the user", async () => {
    const { get } = browser({ id: "bob", type: "password", password: "test-fixture" });
    const controller = new AbortController();
    expect(await readSavedPassword("alice", controller.signal, "optional")).toBe("");
    expect(get).toHaveBeenCalledWith({ password: true, mediation: "optional", signal: controller.signal });

    const restored = readSavedPassword("bob", controller.signal);
    controller.abort();
    expect(await restored).toBe("");
  });

  it("leaves sign-in available if storage is unavailable or requires consent", async () => {
    const { signal } = new AbortController();
    const { get, store } = browser(null, false);
    expect(await readSavedPassword("alice", signal)).toBe("");
    await requestPasswordSave("alice", "test-fixture");
    expect(get).not.toHaveBeenCalled();
    expect(store).not.toHaveBeenCalled();

    const supported = browser(null);
    expect(await readSavedPassword("alice", signal)).toBe("");
    supported.get.mockRejectedValue(new DOMException("Consent needed", "NotAllowedError"));
    expect(await readSavedPassword("alice", signal, "optional")).toBe("");
  });
});

const USERNAME_KEY = "tasi_webui_remembered_username";

export function loadRememberedUsername(): string {
  try {
    return localStorage.getItem(USERNAME_KEY) ?? "";
  } catch {
    return "";
  }
}

export function storeRememberedUsername(username: string): void {
  try {
    if (username) localStorage.setItem(USERNAME_KEY, username);
    else localStorage.removeItem(USERNAME_KEY);
  } catch {
    // Some browsers disable storage in private or managed contexts.
  }
}

type BrowserPasswordCredential = new (data: { id: string; password: string }) => Credential;

export async function requestPasswordSave(username: string, password: string): Promise<void> {
  const PasswordCredential = (window as Window & { PasswordCredential?: BrowserPasswordCredential }).PasswordCredential;
  if (!window.isSecureContext || !PasswordCredential || !navigator.credentials?.store) return;
  try {
    await navigator.credentials.store(new PasswordCredential({ id: username, password }));
  } catch {
    // The browser's save prompt and autocomplete remain available independently.
  }
}

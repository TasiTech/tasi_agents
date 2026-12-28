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

function passwordCredentialConstructor(): BrowserPasswordCredential | undefined {
  if (!window.isSecureContext) return undefined;
  return (window as Window & { PasswordCredential?: BrowserPasswordCredential }).PasswordCredential;
}

export async function requestPasswordSave(username: string, password: string): Promise<void> {
  const PasswordCredential = passwordCredentialConstructor();
  if (!PasswordCredential || !navigator.credentials?.store) return;
  try {
    await navigator.credentials.store(new PasswordCredential({ id: username, password }));
  } catch {
    // The browser's save prompt and autocomplete remain available independently.
  }
}

export async function readSavedPassword(
  username: string,
  signal: AbortSignal,
  mediation: "silent" | "optional" = "silent",
): Promise<string> {
  if (!username || !passwordCredentialConstructor() || !navigator.credentials?.get) return "";
  try {
    const options: CredentialRequestOptions & { password: true } = { password: true, mediation, signal };
    const credential = await navigator.credentials.get(options) as (Credential & { password?: string }) | null;
    if (signal.aborted || credential?.type !== "password" || credential.id !== username) return "";
    return typeof credential.password === "string" ? credential.password : "";
  } catch {
    return "";
  }
}

export interface RevisionHistory { production: number | null; versions: Array<{ version: number; created: number; digest: string }> }
export interface Revision { version: number; created: number; digest: string; payload: Record<string, unknown> }

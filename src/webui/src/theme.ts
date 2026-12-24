export interface ThemeConfig {
  mode?: unknown;
  theme_preset?: unknown;
  accent_color?: unknown;
  density?: unknown;
}

export interface ResolvedThemePalette {
  accent: string;
  dark: boolean;
  preset: ThemePresetKey;
  bgPrimary: string;
  bgSecondary: string;
  bgTertiary: string;
  bgCard: string;
  bgCardHover: string;
  surfaceSoft: string;
  sidebarBg: string;
  gridBlue: string;
  textPrimary: string;
  textSecondary: string;
  textMuted: string;
  border: string;
  shadow: string;
}

type ThemeMode = "light" | "dark" | "system";
type ResolvedThemeMode = "light" | "dark";
export type ThemePresetKey = "default" | "ocean" | "jade" | "custom";

type ThemePresetPalette = Omit<ResolvedThemePalette, "accent" | "dark" | "preset">;

export interface ThemePresetDefinition {
  key: Exclude<ThemePresetKey, "custom">;
  labelEn: string;
  labelZh: string;
  accent: string;
  preview: [string, string, string];
  light: ThemePresetPalette;
  dark: ThemePresetPalette;
}

export const THEME_PRESETS: ThemePresetDefinition[] = [
  {
    key: "default",
    labelEn: "TASI Evergreen",
    labelZh: "TASI 常青绿",
    accent: "#16745F",
    preview: ["#F6F8F7", "#EAF3EE", "#16745F"],
    light: {
      bgPrimary: "#F6F8F7",
      bgSecondary: "#FFFFFF",
      bgTertiary: "#EAF3EE",
      bgCard: "#FFFFFF",
      bgCardHover: "#F3F7F5",
      surfaceSoft: "#F8FAF9",
      sidebarBg: "#FFFFFF",
      gridBlue: "rgba(22, 116, 95, 0.035)",
      textPrimary: "#202D2B",
      textSecondary: "#596662",
      textMuted: "#78857F",
      border: "#E1E7E3",
      shadow: "0 2px 8px rgba(24, 52, 42, 0.025)",
    },
    dark: {
      bgPrimary: "#101B18",
      bgSecondary: "#172520",
      bgTertiary: "#223B31",
      bgCard: "rgba(255, 255, 255, 0.06)",
      bgCardHover: "rgba(255, 255, 255, 0.1)",
      surfaceSoft: "rgba(255, 255, 255, 0.06)",
      sidebarBg: "#14221C",
      gridBlue: "rgba(133, 196, 168, 0.04)",
      textPrimary: "#F0F7F3",
      textSecondary: "#B9CEC3",
      textMuted: "#8BA599",
      border: "rgba(151, 193, 171, 0.18)",
      shadow: "0 12px 32px rgba(0, 0, 0, 0.32)",
    },
  },
  {
    key: "ocean",
    labelEn: "Ocean Teal",
    labelZh: "海洋青",
    accent: "#08979C",
    preview: ["#EAF8F7", "#D7F0EF", "#08979C"],
    light: {
      bgPrimary: "#EAF8F7",
      bgSecondary: "#F7FDFD",
      bgTertiary: "#DDF3F2",
      bgCard: "#FBFEFE",
      bgCardHover: "#F1FBFA",
      surfaceSoft: "#F5FCFB",
      sidebarBg: "#F8FEFD",
      gridBlue: "rgba(8, 151, 156, 0.04)",
      textPrimary: "#102426",
      textSecondary: "#486466",
      textMuted: "#789092",
      border: "#B7E4E3",
      shadow: "0 8px 24px rgba(8, 151, 156, 0.08)",
    },
    dark: {
      bgPrimary: "#0B1C20",
      bgSecondary: "#10282C",
      bgTertiary: "#173A3F",
      bgCard: "rgba(255, 255, 255, 0.06)",
      bgCardHover: "rgba(255, 255, 255, 0.1)",
      surfaceSoft: "rgba(255, 255, 255, 0.06)",
      sidebarBg: "#0D2226",
      gridBlue: "rgba(85, 210, 215, 0.04)",
      textPrimary: "#F1FAFA",
      textSecondary: "#B7D9DA",
      textMuted: "#82A7A9",
      border: "rgba(111, 215, 219, 0.18)",
      shadow: "0 12px 32px rgba(0, 0, 0, 0.32)",
    },
  },
  {
    key: "jade",
    labelEn: "Jade Green",
    labelZh: "玉石绿",
    accent: "#389E0D",
    preview: ["#F0F8EA", "#DDF0D3", "#389E0D"],
    light: {
      bgPrimary: "#F0F8EA",
      bgSecondary: "#FAFEF7",
      bgTertiary: "#E4F4DC",
      bgCard: "#FDFEFB",
      bgCardHover: "#F7FCF3",
      surfaceSoft: "#FAFEF7",
      sidebarBg: "#FBFEF8",
      gridBlue: "rgba(56, 158, 13, 0.04)",
      textPrimary: "#17230F",
      textSecondary: "#54664A",
      textMuted: "#84917D",
      border: "#CBE8BA",
      shadow: "0 8px 24px rgba(56, 158, 13, 0.08)",
    },
    dark: {
      bgPrimary: "#101B12",
      bgSecondary: "#172519",
      bgTertiary: "#203622",
      bgCard: "rgba(255, 255, 255, 0.06)",
      bgCardHover: "rgba(255, 255, 255, 0.1)",
      surfaceSoft: "rgba(255, 255, 255, 0.06)",
      sidebarBg: "#132016",
      gridBlue: "rgba(125, 205, 88, 0.04)",
      textPrimary: "#F5FAF2",
      textSecondary: "#C3D9BA",
      textMuted: "#92A887",
      border: "rgba(150, 216, 118, 0.18)",
      shadow: "0 12px 32px rgba(0, 0, 0, 0.32)",
    },
  },
];

let systemThemeQuery: MediaQueryList | null = null;
let systemThemeListener: ((event: MediaQueryListEvent) => void) | null = null;
let activeTheme: ThemeConfig | null = null;

function normalizeHexColor(value: unknown): string {
  const raw = typeof value === "string" ? value.trim() : "";
  if (/^#[0-9a-fA-F]{6}$/.test(raw)) {
    return raw;
  }
  return "#1677ff";
}

function hexToRgb(hex: string): { r: number; g: number; b: number } {
  const normalized = normalizeHexColor(hex).slice(1);
  return {
    r: Number.parseInt(normalized.slice(0, 2), 16),
    g: Number.parseInt(normalized.slice(2, 4), 16),
    b: Number.parseInt(normalized.slice(4, 6), 16),
  };
}

function shadeHex(hex: string, percent: number): string {
  const { r, g, b } = hexToRgb(hex);
  const factor = 1 + percent / 100;
  const clamp = (value: number): number => Math.max(0, Math.min(255, Math.round(value)));
  return `#${[clamp(r * factor), clamp(g * factor), clamp(b * factor)]
    .map((value) => value.toString(16).padStart(2, "0"))
    .join("")}`;
}

function mixHex(foreground: string, background: string, amount: number): string {
  const fg = hexToRgb(foreground);
  const bg = hexToRgb(background);
  const clamp = (value: number): number => Math.max(0, Math.min(255, Math.round(value)));
  return `#${[
    clamp(fg.r * amount + bg.r * (1 - amount)),
    clamp(fg.g * amount + bg.g * (1 - amount)),
    clamp(fg.b * amount + bg.b * (1 - amount)),
  ]
    .map((value) => value.toString(16).padStart(2, "0"))
    .join("")}`;
}

function normalizeThemeMode(value: unknown): ThemeMode {
  if (value === "dark" || value === "system") {
    return value;
  }
  return "light";
}

function normalizeThemePreset(value: unknown): ThemePresetKey {
  if (typeof value !== "string") {
    return "default";
  }
  if (value === "custom" || THEME_PRESETS.some((preset) => preset.key === value)) {
    return value as ThemePresetKey;
  }
  return "default";
}

function isSystemDark(): boolean {
  return typeof window !== "undefined" && typeof window.matchMedia === "function" && window.matchMedia("(prefers-color-scheme: dark)").matches;
}

function resolveThemeMode(mode: ThemeMode): ResolvedThemeMode {
  if (mode === "dark" || (mode === "system" && isSystemDark())) {
    return "dark";
  }
  return "light";
}

export function getThemePalette(theme: ThemeConfig | null | undefined): ResolvedThemePalette {
  const presetKey = normalizeThemePreset(theme?.theme_preset);
  const preset = THEME_PRESETS.find((item) => item.key === presetKey);
  const accent = preset && presetKey !== "custom" ? preset.accent : normalizeHexColor(theme?.accent_color);
  const mode = normalizeThemeMode(theme?.mode);
  const dark = resolveThemeMode(mode) === "dark";

  if (preset && presetKey !== "custom") {
    return {
      ...(dark ? preset.dark : preset.light),
      accent: dark && presetKey === "default" ? "#6DC5A3" : accent,
      dark,
      preset: preset.key,
    };
  }

  if (dark) {
    return {
      accent,
      dark,
      preset: "custom",
      bgPrimary: mixHex(accent, "#0f141f", 0.16),
      bgSecondary: mixHex(accent, "#171d2b", 0.1),
      bgTertiary: mixHex(accent, "#222b3d", 0.16),
      bgCard: "rgba(255, 255, 255, 0.06)",
      bgCardHover: "rgba(255, 255, 255, 0.1)",
      surfaceSoft: "rgba(255, 255, 255, 0.06)",
      sidebarBg: mixHex(accent, "#111827", 0.1),
      gridBlue: "rgba(120, 168, 255, 0.035)",
      textPrimary: "#F4F7FB",
      textSecondary: "#B8C2D8",
      textMuted: "#8793AC",
      border: "rgba(255, 255, 255, 0.12)",
      shadow: "0 12px 32px rgba(0, 0, 0, 0.32)",
    };
  }

  return {
    accent,
    dark,
    preset: "custom",
    bgPrimary: mixHex(accent, "#ffffff", 0.1),
    bgSecondary: "#ffffff",
    bgTertiary: mixHex(accent, "#ffffff", 0.14),
    bgCard: "#ffffff",
    bgCardHover: mixHex(accent, "#ffffff", 0.09),
    surfaceSoft: mixHex(accent, "#ffffff", 0.07),
    sidebarBg: mixHex(accent, "#ffffff", 0.045),
    gridBlue: "rgba(34, 102, 214, 0.035)",
    textPrimary: "rgba(0, 0, 0, 0.88)",
    textSecondary: "rgba(0, 0, 0, 0.65)",
    textMuted: "rgba(0, 0, 0, 0.45)",
    border: "#D9D9D9",
    shadow: "0 8px 24px rgba(0, 0, 0, 0.06)",
  };
}

function getContrastText(hex: string): string {
  const { r, g, b } = hexToRgb(hex);
  const toLinear = (channel: number): number => {
    const value = channel / 255;
    return value <= 0.03928 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4;
  };
  const luminance = 0.2126 * toLinear(r) + 0.7152 * toLinear(g) + 0.0722 * toLinear(b);
  return luminance > 0.55 ? "#061611" : "#ffffff";
}

function syncSystemThemeListener(mode: ThemeMode): void {
  if (typeof window === "undefined" || typeof window.matchMedia !== "function") {
    return;
  }
  if (mode !== "system") {
    if (systemThemeQuery && systemThemeListener) {
      systemThemeQuery.removeEventListener("change", systemThemeListener);
    }
    systemThemeQuery = null;
    systemThemeListener = null;
    return;
  }

  if (systemThemeQuery && systemThemeListener) {
    return;
  }

  systemThemeQuery = window.matchMedia("(prefers-color-scheme: dark)");
  systemThemeListener = () => applyThemeToDocument(activeTheme);
  systemThemeQuery.addEventListener("change", systemThemeListener);
}

function applyThemeToDocument(theme: ThemeConfig | null | undefined): void {
  if (typeof document === "undefined") {
    return;
  }

  const root = document.documentElement;
  const palette = getThemePalette(theme);
  const accent = palette.accent;
  const { r, g, b } = hexToRgb(accent);
  const density = theme?.density === "compact" ? "compact" : "comfortable";
  const mode = normalizeThemeMode(theme?.mode);
  const resolvedMode = resolveThemeMode(mode);
  const dark = palette.dark;

  root.dataset.theme = mode;
  root.dataset.resolvedTheme = resolvedMode;
  root.dataset.density = density;
  root.style.colorScheme = resolvedMode;

  root.style.setProperty("--bg-primary", palette.bgPrimary);
  root.style.setProperty("--bg-secondary", palette.bgSecondary);
  root.style.setProperty("--bg-tertiary", palette.bgTertiary);
  root.style.setProperty("--bg-card", palette.bgCard);
  root.style.setProperty("--bg-card-hover", palette.bgCardHover);
  root.style.setProperty("--surface-soft", palette.surfaceSoft);
  root.style.setProperty("--sidebar-bg", palette.sidebarBg);
  root.style.setProperty("--text-primary", palette.textPrimary);
  root.style.setProperty("--text-secondary", palette.textSecondary);
  root.style.setProperty("--text-muted", palette.textMuted);
  root.style.setProperty("--border", palette.border);
  root.style.setProperty("--danger", dark ? "#ff7875" : "#ff4d4f");
  root.style.setProperty("--warn", dark ? "#ffd666" : "#faad14");
  root.style.setProperty("--shadow", palette.shadow);
  root.style.setProperty("--sidebar-shadow", dark ? "6px 0 18px rgba(0, 0, 0, 0.26)" : "1px 0 0 rgba(5, 5, 5, 0.06)");
  root.style.setProperty("--count-badge-bg", dark ? "rgba(255, 255, 255, 0.08)" : "rgba(0, 0, 0, 0.06)");
  root.style.setProperty("--accent", accent);
  root.style.setProperty("--accent-strong", shadeHex(accent, dark ? 22 : -18));
  root.style.setProperty("--accent-blue", shadeHex(accent, dark ? 12 : -8));
  root.style.setProperty("--accent-dim", `rgba(${r}, ${g}, ${b}, ${dark ? "0.18" : "0.12"})`);
  root.style.setProperty("--accent-glow", `rgba(${r}, ${g}, ${b}, ${dark ? "0.26" : "0.18"})`);
  root.style.setProperty("--border-active", `rgba(${r}, ${g}, ${b}, ${dark ? "0.5" : "0.42"})`);
  root.style.setProperty("--grid-accent", `rgba(${r}, ${g}, ${b}, ${dark ? "0.055" : "0.035"})`);
  root.style.setProperty("--grid-blue", palette.gridBlue);
  root.style.setProperty("--ok", accent);
  root.style.setProperty("--link-hover", shadeHex(accent, dark ? 28 : -28));
  root.style.setProperty("--primary-button-text", getContrastText(accent));
  root.style.setProperty("--radius", density === "compact" ? "6px" : "10px");
  root.style.setProperty("--radius-sm", "6px");
}

export function applyThemeConfig(theme: ThemeConfig | null | undefined): void {
  activeTheme = theme ?? null;
  const mode = normalizeThemeMode(theme?.mode);
  syncSystemThemeListener(mode);
  applyThemeToDocument(activeTheme);
}

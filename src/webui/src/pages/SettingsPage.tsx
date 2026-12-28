import { useCallback, useEffect, useMemo, useState } from "react";
import type { ChangeEvent } from "react";
import { ApiClient } from "../api/client";
import type { AllowedPhoneRecord, UserRecord } from "../api/client";
import ResetPasswordDialog from "../components/ResetPasswordDialog";
import PersonalizationSettings from "../components/PersonalizationSettings";
import { AgentConcurrencySettings } from "../components/AgentRuntimeSettingsCard";
import { applyThemeConfig, THEME_PRESETS } from "../theme";
import type { ThemePresetKey } from "../theme";
import type { AuthUser, TranslateFn } from "../types";
import { audioFields, bootstrapAdminFields, documentFields, documentParserFields, generationFields, kbConnectionFields,
  ocrFields, officeFields, parseSettingsField, providerExtraFields,
  type SettingField } from "../utils/settingsFields";

interface SettingsPageProps {
  api: ApiClient;
  userId: string;
  tr: TranslateFn;
  host: string;
  port: number;
  role?: "admin" | "user";
  authUser: AuthUser;
  onAuthChange: (user: AuthUser) => void;
  onConnectionChange: (next: { host: string; port: number; userId: string }) => void;
  onSaveDefaults: () => void;
  onThemeChange?: (theme: Record<string, unknown>) => void;
  onBrandChange?: (brand: Record<string, unknown>) => void;
}

type SettingsTab = "profile" | "personalization" | "service" | "model" | "channel" | "knowledge" | "document" | "users" | "theme" | "brand";
type ModelTab = "llm" | "live" | "asr" | "tts" | "embedding" | "rerank" | "imageEmbedding" | "imageCaption";
type ChannelTab = "email" | "wechat";
type DocumentParserType = "mineru" | "paddleocr";
type MinerUBackend = "pipeline" | "vlm-http-client";
type PaddleOcrMode = "local" | "server";
type DocumentChunkMode = "markdown" | "hybrid" | "recursive" | "fixed_size" | "sentence" | "paragraph" | "page" | "qa_pair" | "structure" | "semantic";

const LEGACY_MODEL_FIELDS = ["model_name", "api_key_name", "supports_tools", "supports_tool_choice", "max_tokens"];
const DOCUMENT_PARSER_TYPES: DocumentParserType[] = ["mineru", "paddleocr"];
const DOCUMENT_CHUNK_MODES: DocumentChunkMode[] = ["markdown", "hybrid", "recursive", "fixed_size", "sentence", "paragraph", "page", "qa_pair", "structure", "semantic"];
const MINERU_BACKENDS: MinerUBackend[] = ["pipeline", "vlm-http-client"];
const PADDLEOCR_MODES: PaddleOcrMode[] = ["server", "local"];
const PADDLEOCR_SERVER_BACKENDS = ["vllm-server", "sglang-server", "fastdeploy-server", "mlx-vlm-server", "llama-cpp-server"];
type ProviderOption = { value: string; label: string };

function normalizeThemePresetKey(value: unknown): ThemePresetKey {
  if (THEME_PRESETS.some((preset) => preset.key === value)) {
    return value as ThemePresetKey;
  }
  return "default";
}

const LLM_PROVIDER_OPTIONS: ProviderOption[] = [
  { value: "openai", label: "OpenAI Compatible" },
  { value: "deepseek", label: "DeepSeek" },
  { value: "qwen", label: "Qwen / DashScope" },
  { value: "vllm", label: "vLLM" },
  { value: "kimi", label: "Kimi / Moonshot" },
  { value: "moonshot", label: "Moonshot" },
  { value: "zhipu", label: "GLM / Zhipu" },
  { value: "stepfun", label: "StepFun" },
  { value: "doubao", label: "Doubao" },
  { value: "siliconflow", label: "SiliconFlow" },
];

const TEXT_EMBEDDING_PROVIDER_OPTIONS: ProviderOption[] = [
  { value: "openai", label: "OpenAI Compatible" },
  { value: "qwen", label: "Qwen / DashScope" },
  { value: "vllm", label: "vLLM" },
  { value: "zhipu", label: "Zhipu" },
];

const RERANK_PROVIDER_OPTIONS: ProviderOption[] = [
  { value: "openai", label: "OpenAI Compatible" },
  { value: "qwen", label: "Qwen / DashScope" },
  { value: "vllm", label: "vLLM" },
];

const IMAGE_EMBEDDING_PROVIDER_OPTIONS: ProviderOption[] = [
  { value: "openai", label: "OpenAI Compatible" },
  { value: "qwen", label: "Qwen / DashScope" },
  { value: "vllm", label: "vLLM" },
];

const IMAGE_CAPTION_PROVIDER_OPTIONS: ProviderOption[] = [
  { value: "openai", label: "OpenAI Compatible" },
  { value: "qwen", label: "Qwen / DashScope" },
  { value: "vllm", label: "vLLM" },
  { value: "zhipu", label: "Zhipu" },
  { value: "stepfun", label: "StepFun" },
];

function canonicalProviderValue(value: string): string {
  const normalized = value.trim().toLowerCase();
  if (["dashscope", "aliyun", "alibaba"].includes(normalized)) {
    return "qwen";
  }
  if (normalized === "glm") {
    return "zhipu";
  }
  return normalized;
}

function supportedProviderValue(options: ProviderOption[], value: string, fallback = "openai"): string {
  const provider = canonicalProviderValue(value);
  return options.some((option) => option.value === provider) ? provider : fallback;
}

function providerOptionsFor(options: ProviderOption[]): ProviderOption[] {
  return options;
}

function inferProviderFromConfig(section: Record<string, unknown>, params: Record<string, unknown>, fallback = "openai"): string {
  const configured = asString(section.provider || section.vendor || params.provider || params.vendor).trim();
  if (configured) {
    return configured;
  }
  const apiFormat = asString(params.api_format || params.input_format).trim();
  if (apiFormat === "vllm_v2_embed") {
    return "vllm";
  }
  if (apiFormat === "dashscope_multimodal") {
    return "qwen";
  }
  const url = `${asString(params.endpoint)} ${asString(params.base_url)}`.toLowerCase();
  if (url.includes("dashscope") || url.includes("aliyuncs")) {
    return "qwen";
  }
  if (url.includes("/v2/embed")) {
    return "vllm";
  }
  return fallback;
}

function imageEmbeddingApiFormatFor(provider: string, currentFormat: string): string {
  const normalized = provider.trim().toLowerCase();
  if (normalized === "vllm") {
    return "vllm_v2_embed";
  }
  if (["qwen", "dashscope", "aliyun", "alibaba"].includes(normalized)) {
    return "dashscope_multimodal";
  }
  return currentFormat.trim();
}

function splitConfiguredUrl(url: string, kind: "embedding" | "rerank" | "imageEmbedding" | "caption"): { base_url: string; endpoint: string } {
  const value = url.trim();
  if (!value) {
    return { base_url: "", endpoint: "" };
  }
  const lower = value.toLowerCase().replace(/\/$/, "");
  const endpointSuffixes =
    kind === "rerank"
      ? ["/rerank", "/reranks"]
      : kind === "imageEmbedding"
        ? ["/embeddings", "/v2/embed", "/multimodal-embedding"]
        : kind === "caption"
          ? ["/chat/completions"]
          : ["/embeddings"];
  if (endpointSuffixes.some((suffix) => lower.endsWith(suffix))) {
    return { base_url: "", endpoint: value.replace(/\/$/, "") };
  }
  return { base_url: value.replace(/\/$/, ""), endpoint: "" };
}

type ProviderPresetKind = "llm" | "embedding" | "rerank" | "imageEmbedding" | "caption";

function providerPreset(provider: string, kind: ProviderPresetKind): { model: string; url: string; apiFormat?: string } {
  const normalized = provider.trim().toLowerCase();
  if (normalized === "openai") {
    if (kind === "embedding") {
      return { model: "text-embedding-3-large", url: "https://api.openai.com/v1" };
    }
    if (kind === "caption") {
      return { model: "gpt-4o-mini", url: "https://api.openai.com/v1" };
    }
    return { model: "gpt-4o-mini", url: "https://api.openai.com/v1" };
  }
  if (normalized === "vllm") {
    if (kind === "llm" || kind === "caption") {
      return { model: "Qwen/Qwen3-32B", url: "http://192.168.12.48:60100/v1" };
    }
    if (kind === "embedding") {
      return { model: "Qwen/Qwen3-Embedding-0.6B", url: "http://192.168.12.48:60300/v1" };
    }
    if (kind === "imageEmbedding") {
      return { model: "Qwen/Qwen3-VL-Embedding-2B", url: "http://192.168.12.48:60300/v2/embed", apiFormat: "vllm_v2_embed" };
    }
    return { model: "Qwen/Qwen3-Reranker-0.6B", url: "http://192.168.12.48:60300/v1" };
  }
  if (["qwen", "dashscope", "aliyun", "alibaba"].includes(normalized)) {
    if (kind === "embedding") {
      return { model: "text-embedding-v4", url: "https://dashscope.aliyuncs.com/compatible-mode/v1" };
    }
    if (kind === "rerank") {
      return { model: "qwen3-rerank", url: "https://dashscope.aliyuncs.com/compatible-api/v1/reranks" };
    }
    if (kind === "imageEmbedding") {
      return {
        model: "qwen3-vl-embedding",
        url: "https://dashscope.aliyuncs.com/api/v1/services/embeddings/multimodal-embedding/multimodal-embedding",
        apiFormat: "dashscope_multimodal",
      };
    }
    if (kind === "caption") {
      return { model: "qwen-vl-plus", url: "https://dashscope.aliyuncs.com/compatible-mode/v1" };
    }
    return { model: "qwen-plus", url: "https://dashscope.aliyuncs.com/compatible-mode/v1" };
  }
  if (["glm", "zhipu"].includes(normalized)) {
    if (kind === "embedding") {
      return { model: "embedding-3", url: "https://open.bigmodel.cn/api/paas/v4" };
    }
    if (kind === "caption") {
      return { model: "glm-4.5v", url: "https://open.bigmodel.cn/api/paas/v4" };
    }
    if (kind === "llm") {
      return { model: "glm-5.2", url: "https://open.bigmodel.cn/api/paas/v4" };
    }
    return { model: "", url: "" };
  }
  if (normalized === "stepfun") {
    if (kind === "caption") {
      return { model: "step-1v-8k", url: "https://api.stepfun.com/v1" };
    }
    if (kind === "llm") {
      return { model: "step-3.5-flash", url: "https://api.stepfun.com/v1" };
    }
    return { model: "", url: "" };
  }
  if (["kimi", "moonshot"].includes(normalized)) {
    if (kind === "llm") {
      return { model: "moonshot-v1-8k", url: "https://api.moonshot.cn/v1" };
    }
    return { model: "", url: "" };
  }
  if (normalized === "doubao") {
    if (kind === "llm") {
      return { model: "doubao-seed-1-6-250615", url: "https://ark.cn-beijing.volces.com/api/v3" };
    }
    return { model: "", url: "" };
  }
  if (normalized === "siliconflow") {
    if (kind === "llm") {
      return { model: "Qwen/Qwen3-32B", url: "https://api.siliconflow.cn/v1" };
    }
    return { model: "", url: "" };
  }
  if (normalized === "deepseek" && kind === "llm") {
    return { model: "deepseek-chat", url: "https://api.deepseek.com/v1" };
  }
  return { model: "", url: "" };
}

function asRecord(value: unknown): Record<string, unknown> {
  return value && typeof value === "object" && !Array.isArray(value) ? (value as Record<string, unknown>) : {};
}

function asString(value: unknown, fallback = ""): string {
  return typeof value === "string" ? value : fallback;
}

function firstNonEmptyString(...values: unknown[]): string {
  for (const value of values) {
    const text = typeof value === "string" ? value.trim() : "";
    if (text) {
      return text;
    }
  }
  return "";
}

function asNumber(value: unknown, fallback: number): number {
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : fallback;
}

function positiveNumber(value: unknown, fallback: number): number {
  const parsed = Number(value);
  return Number.isFinite(parsed) && parsed > 0 ? parsed : fallback;
}

function asBoolean(value: unknown): boolean {
  return Boolean(value);
}

function asDocumentParserType(value: unknown, fallback: DocumentParserType = "mineru"): DocumentParserType {
  const normalized = typeof value === "string" ? value.trim().toLowerCase() : "";
  return DOCUMENT_PARSER_TYPES.includes(normalized as DocumentParserType) ? (normalized as DocumentParserType) : fallback;
}

function asDocumentChunkMode(value: unknown, fallback: DocumentChunkMode = "markdown"): DocumentChunkMode {
  const normalized = typeof value === "string" ? value.trim().toLowerCase().replace(/-/g, "_") : "";
  return DOCUMENT_CHUNK_MODES.includes(normalized as DocumentChunkMode) ? (normalized as DocumentChunkMode) : fallback;
}

function asMinerUBackend(value: unknown, fallback: MinerUBackend = "vlm-http-client"): MinerUBackend {
  return MINERU_BACKENDS.includes(value as MinerUBackend) ? (value as MinerUBackend) : fallback;
}

function asPaddleOcrMode(value: unknown, fallback: PaddleOcrMode = "server"): PaddleOcrMode {
  const normalized = typeof value === "string" ? value.trim().toLowerCase() : "";
  return PADDLEOCR_MODES.includes(normalized as PaddleOcrMode) ? (normalized as PaddleOcrMode) : fallback;
}

function inferPaddleOcrMode(paddleocr: Record<string, unknown>): PaddleOcrMode {
  const mode = asString(paddleocr.mode).trim().toLowerCase();
  const backend = asString(paddleocr.vl_rec_backend).trim().toLowerCase();
  if (mode === "local" || ["local", "none", "paddle", "paddlepaddle"].includes(backend)) {
    return "local";
  }
  return asPaddleOcrMode(mode, "server");
}

function formatExtraArgs(value: unknown): string {
  if (Array.isArray(value)) {
    return value.map((item) => String(item)).join(" ");
  }
  return asString(value);
}

function sectionOf(settings: Record<string, unknown>, key: string): Record<string, unknown> {
  return asRecord(settings[key]);
}

function withoutLegacyModelFields(model: Record<string, unknown>): Record<string, unknown> {
  const next = { ...model };
  LEGACY_MODEL_FIELDS.forEach((key) => delete next[key]);
  return next;
}

export default function SettingsPage({
  api,
  userId,
  host,
  port,
  role = "user",
  authUser,
  onAuthChange,
  onConnectionChange,
  onSaveDefaults,
  onThemeChange,
  onBrandChange,
  tr,
}: SettingsPageProps): JSX.Element {
  const isAdmin = role === "admin";
  const [activeTab, setActiveTab] = useState<SettingsTab>("profile");
  const [modelTab, setModelTab] = useState<ModelTab>("llm");
  const [channelTab, setChannelTab] = useState<ChannelTab>("email");
  const [settings, setSettings] = useState<Record<string, unknown>>({});
  const [extraDrafts, setExtraDrafts] = useState<Record<string, string | boolean>>({});
  const [settingsLoaded, setSettingsLoaded] = useState(false);
  const [workspaceBasePath, setWorkspaceBasePath] = useState("");
  const [logLevel, setLogLevel] = useState("DEBUG");
  const [databaseType, setDatabaseType] = useState("sqlite");
  const [redisHost, setRedisHost] = useState("");
  const [redisPort, setRedisPort] = useState(6379);
  const [redisDb, setRedisDb] = useState(0);
  const [redisPassword, setRedisPassword] = useState("");
  const [sqlitePath, setSqlitePath] = useState("");
  const [redisMaxConnections, setRedisMaxConnections] = useState(20);
  const [logPath, setLogPath] = useState("");
  const [memoryBackend, setMemoryBackend] = useState("file");
  const [memoryTopK, setMemoryTopK] = useState(5);

  const [selectedModelName, setSelectedModelName] = useState("");
  const [newModelName, setNewModelName] = useState("");
  const [defaultModel, setDefaultModel] = useState("");
  const [vendor, setVendor] = useState("openai");
  const [baseUrl, setBaseUrl] = useState("");
  const [apiKey, setApiKey] = useState("");
  const [supportsResponseFormat, setSupportsResponseFormat] = useState(false);
  const [retryWithoutResponseFormatOnTimeout, setRetryWithoutResponseFormatOnTimeout] = useState(false);
  const [selectedLiveModelName, setSelectedLiveModelName] = useState("");
  const [newLiveModelName, setNewLiveModelName] = useState("");
  const [defaultLiveModel, setDefaultLiveModel] = useState("");
  const [liveVendor, setLiveVendor] = useState("openai");
  const [liveBaseUrl, setLiveBaseUrl] = useState("");
  const [liveApiKey, setLiveApiKey] = useState("");
  const [liveSupportsResponseFormat, setLiveSupportsResponseFormat] = useState(false);
  const [liveRetryWithoutResponseFormatOnTimeout, setLiveRetryWithoutResponseFormatOnTimeout] = useState(false);

  const [asrType, setAsrType] = useState("");
  const [asrBaseUrl, setAsrBaseUrl] = useState("");
  const [asrApiKey, setAsrApiKey] = useState("");
  const [asrModel, setAsrModel] = useState("");
  const [asrAudioFormat, setAsrAudioFormat] = useState("pcm");
  const [asrSampleRate, setAsrSampleRate] = useState(16000);

  const [ttsType, setTtsType] = useState("");
  const [ttsBaseUrl, setTtsBaseUrl] = useState("");
  const [ttsApiKey, setTtsApiKey] = useState("");
  const [ttsModel, setTtsModel] = useState("");
  const [ttsVoice, setTtsVoice] = useState("");
  const [ttsFormat, setTtsFormat] = useState("pcm");
  const [ttsSampleRate, setTtsSampleRate] = useState(16000);
  const [ttsChannels, setTtsChannels] = useState(1);
  const [ttsVolume, setTtsVolume] = useState(70);
  const [ttsSpeechRate, setTtsSpeechRate] = useState(1);
  const [ttsPitchRate, setTtsPitchRate] = useState(0);

  const [embeddingModelName, setEmbeddingModelName] = useState("");
  const [embeddingProvider, setEmbeddingProvider] = useState("openai");
  const [embeddingBaseUrl, setEmbeddingBaseUrl] = useState("");
  const [embeddingApiKey, setEmbeddingApiKey] = useState("");
  const [embeddingTimeout, setEmbeddingTimeout] = useState(60);
  const [embeddingBatchSize, setEmbeddingBatchSize] = useState(10);
  const [embeddingDimensions, setEmbeddingDimensions] = useState(0);
  const [rerankModelName, setRerankModelName] = useState("");
  const [rerankProvider, setRerankProvider] = useState("openai");
  const [rerankBaseUrl, setRerankBaseUrl] = useState("");
  const [rerankApiKey, setRerankApiKey] = useState("");
  const [rerankTimeout, setRerankTimeout] = useState(60);
  const [imageEmbeddingModelName, setImageEmbeddingModelName] = useState("");
  const [imageEmbeddingProvider, setImageEmbeddingProvider] = useState("openai");
  const [imageEmbeddingBaseUrl, setImageEmbeddingBaseUrl] = useState("");
  const [imageEmbeddingApiKey, setImageEmbeddingApiKey] = useState("");
  const [imageEmbeddingApiFormat, setImageEmbeddingApiFormat] = useState("");
  const [imageEmbeddingDim, setImageEmbeddingDim] = useState(2048);
  const [imageEmbeddingDimension, setImageEmbeddingDimension] = useState(0);
  const [imageEmbeddingTimeout, setImageEmbeddingTimeout] = useState(60);
  const [imageCaptionEnabled, setImageCaptionEnabled] = useState(false);
  const [imageCaptionSource, setImageCaptionSource] = useState("auto");
  const [imageCaptionModelName, setImageCaptionModelName] = useState("");
  const [imageCaptionProvider, setImageCaptionProvider] = useState("openai");
  const [imageCaptionBaseUrl, setImageCaptionBaseUrl] = useState("");
  const [imageCaptionApiKey, setImageCaptionApiKey] = useState("");
  const [imageCaptionTimeout, setImageCaptionTimeout] = useState<number | "">(60);
  const [imageCaptionTemperature, setImageCaptionTemperature] = useState(0.1);
  const [imageCaptionMaxTokens, setImageCaptionMaxTokens] = useState(512);
  const [imageCaptionDisableThinking, setImageCaptionDisableThinking] = useState(true);
  const [imageCaptionParserJsonMaxChars, setImageCaptionParserJsonMaxChars] = useState(1200);
  const [imageCaptionPrompt, setImageCaptionPrompt] = useState("");

  const [emailEnabled, setEmailEnabled] = useState(false);
  const [emailHost, setEmailHost] = useState("");
  const [emailPort, setEmailPort] = useState(465);
  const [emailUsername, setEmailUsername] = useState("");
  const [emailPassword, setEmailPassword] = useState("");
  const [emailFrom, setEmailFrom] = useState("");
  const [emailTo, setEmailTo] = useState("");
  const [emailUseTls, setEmailUseTls] = useState(true);
  const [wechatEnabled, setWechatEnabled] = useState(false);
  const [wechatPluginName, setWechatPluginName] = useState("clawbot");
  const [wechatBindUrl, setWechatBindUrl] = useState("https://ilinkai.weixin.qq.com");
  const [wechatBaseUrl, setWechatBaseUrl] = useState("https://ilinkai.weixin.qq.com");
  const [wechatBotToken, setWechatBotToken] = useState("");
  const [wechatBotId, setWechatBotId] = useState("");
  const [wechatSessionId, setWechatSessionId] = useState("");

  const [themeMode, setThemeMode] = useState("light");
  const [themePreset, setThemePreset] = useState<ThemePresetKey>("default");
  const [accentColor, setAccentColor] = useState("#2266d6");
  const [brandName, setBrandName] = useState("TASI Agents");
  const [brandShortName, setBrandShortName] = useState("TASI");
  const [brandLogoText, setBrandLogoText] = useState("TA");
  const [brandLogoUrl, setBrandLogoUrl] = useState("");
  const [brandTaglineZh, setBrandTaglineZh] = useState("智能体空间");
  const [brandTaglineEn, setBrandTaglineEn] = useState("WORKSPACE");
  const [kbServerUrl, setKbServerUrl] = useState("");
  const [kbDbType, setKbDbType] = useState("file");
  const [kbDbPersistDirectory, setKbDbPersistDirectory] = useState("");
  const [kbDbUrl, setKbDbUrl] = useState("");
  const [kbDbKey, setKbDbKey] = useState("");
  const [kbDbUsername, setKbDbUsername] = useState("");
  const [kbDbPassword, setKbDbPassword] = useState("");
  const [kbRetrievalType, setKbRetrievalType] = useState("rt_hybrid");
  const [kbTopK, setKbTopK] = useState(3);
  const [kbThreshold, setKbThreshold] = useState(0.1);
  const [docParserType, setDocParserType] = useState<DocumentParserType>("mineru");
  const [docParserBackend, setDocParserBackend] = useState<MinerUBackend>("vlm-http-client");
  const [docMineruServerUrl, setDocMineruServerUrl] = useState("http://127.0.0.1:30000");
  const [docPaddleOcrMode, setDocPaddleOcrMode] = useState<PaddleOcrMode>("server");
  const [docPaddleOcrBackend, setDocPaddleOcrBackend] = useState("vllm-server");
  const [docPaddleOcrServerUrl, setDocPaddleOcrServerUrl] = useState("");
  const [docPaddleOcrApiModelName, setDocPaddleOcrApiModelName] = useState("PaddleOCR-VL-0.9B");
  const [docPaddleOcrLocalModelName, setDocPaddleOcrLocalModelName] = useState("PaddleOCR-VL-0.9B");
  const [docPaddleOcrApiKey, setDocPaddleOcrApiKey] = useState("");
  const [docPaddleOcrMaxConcurrency, setDocPaddleOcrMaxConcurrency] = useState("");
  const [docPaddleOcrDevice, setDocPaddleOcrDevice] = useState("");
  const [docPaddleOcrPipelineVersion, setDocPaddleOcrPipelineVersion] = useState("");
  const [docPaddleOcrModelDir, setDocPaddleOcrModelDir] = useState("");
  const [docPaddleOcrLayoutModelDir, setDocPaddleOcrLayoutModelDir] = useState("");
  const [docPaddleOcrRequireLocalModels, setDocPaddleOcrRequireLocalModels] = useState(false);
  const [docPaddleOcrIdleTimeout, setDocPaddleOcrIdleTimeout] = useState(300);
  const [docPaddleOcrUseLayoutDetection, setDocPaddleOcrUseLayoutDetection] = useState(true);
  const [docPaddleOcrUseDocOrientationClassify, setDocPaddleOcrUseDocOrientationClassify] = useState(false);
  const [docPaddleOcrUseDocUnwarping, setDocPaddleOcrUseDocUnwarping] = useState(false);
  const [docPaddleOcrUseChartRecognition, setDocPaddleOcrUseChartRecognition] = useState(false);
  const [docPaddleOcrUseSealRecognition, setDocPaddleOcrUseSealRecognition] = useState(false);
  const [docPaddleOcrUseOcrForImageBlock, setDocPaddleOcrUseOcrForImageBlock] = useState(false);
  const [docPaddleOcrExtraArgs, setDocPaddleOcrExtraArgs] = useState("");
  const [docStoreMode, setDocStoreMode] = useState("local");
  const [docChunkMode, setDocChunkMode] = useState<DocumentChunkMode>("markdown");
  const [docEngineFileSize, setDocEngineFileSize] = useState(1073741824);
  const [docEnginePageSize, setDocEnginePageSize] = useState(9999);
  const [docMaxPageSize, setDocMaxPageSize] = useState(100);
  const [docMarkerEngineBs, setDocMarkerEngineBs] = useState(4);
  const [docPicWidth, setDocPicWidth] = useState(336);

  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [profileError, setProfileError] = useState("");
  const [profileUsername, setProfileUsername] = useState(authUser.username);
  const [profilePhone, setProfilePhone] = useState(authUser.phone || "");
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [adminUsers, setAdminUsers] = useState<UserRecord[]>([]);
  const [resetTarget, setResetTarget] = useState<UserRecord>();
  const [allowedPhones, setAllowedPhones] = useState<AllowedPhoneRecord[]>([]);
  const [newUserPhone, setNewUserPhone] = useState("");

  const applyProviderPreset = (
    nextProvider: string,
    kind: ProviderPresetKind,
    setters: {
      setProvider: (value: string) => void;
      setModel?: (value: string) => void;
      setUrl?: (value: string) => void;
      setApiFormat?: (value: string) => void;
    },
  ): void => {
    const preset = providerPreset(nextProvider, kind);
    setters.setProvider(nextProvider);
    if (setters.setModel && preset.model) {
      setters.setModel(preset.model);
    }
    if (setters.setUrl && preset.url) {
      setters.setUrl(preset.url);
    }
    if (setters.setApiFormat && preset.apiFormat !== undefined) {
      setters.setApiFormat(preset.apiFormat);
    }
  };

  const llms = useMemo(() => {
    const raw = sectionOf(settings, "llms");
    return Object.fromEntries(Object.entries(raw).filter(([, value]) => value && typeof value === "object")) as Record<
      string,
      Record<string, unknown>
    >;
  }, [settings]);
  const modelNames = useMemo(() => Object.keys(llms).sort(), [llms]);
  const liveModels = useMemo(() => {
    const raw = sectionOf(settings, "live_models");
    return Object.fromEntries(Object.entries(raw).filter(([, value]) => value && typeof value === "object")) as Record<
      string,
      Record<string, unknown>
    >;
  }, [settings]);
  const liveModelNames = useMemo(() => Object.keys(liveModels).sort(), [liveModels]);

  const refresh = useCallback(async () => {
    setError("");
    setSettingsLoaded(false);
    setApiKey("");
    setLiveApiKey("");
    setAsrApiKey("");
    setTtsApiKey("");
    setEmbeddingApiKey("");
    setRerankApiKey("");
    setImageEmbeddingApiKey("");
    setImageCaptionApiKey("");
    setDocPaddleOcrApiKey("");
    setRedisPassword("");
    setEmailPassword("");
    setWechatBotToken("");
    setWechatSessionId("");
    setKbDbKey("");
    setKbDbPassword("");
    try {
      const result = await api.getSettings(userId);
      const nextSettings = result.settings || {};
      setSettings(nextSettings);
      setExtraDrafts({});
      setSelectedModelName((prev) => {
        const names = Object.keys(sectionOf(nextSettings, "llms"));
        const configuredDefault = asString(nextSettings.default_llm);
        return configuredDefault && names.includes(configuredDefault) ? configuredDefault : names.includes(prev) ? prev : names[0] || "";
      });
      setDefaultModel(asString(nextSettings.default_llm));
      setSelectedLiveModelName((prev) => {
        const names = Object.keys(sectionOf(nextSettings, "live_models"));
        const configuredDefault = asString(nextSettings.default_live_model);
        return configuredDefault && names.includes(configuredDefault) ? configuredDefault : names.includes(prev) ? prev : names[0] || "";
      });
      setDefaultLiveModel(asString(nextSettings.default_live_model));

      const workspace = sectionOf(nextSettings, "workspace");
      setWorkspaceBasePath(asString(workspace.base_path));

      const log = sectionOf(nextSettings, "log");
      setLogPath(asString(log.log_path));
      setLogLevel(asString(log.log_level, "DEBUG"));

      const database = sectionOf(nextSettings, "database");
      setDatabaseType(asString(database.type, "sqlite"));
      const redis = sectionOf(database, "redis");
      setSqlitePath(asString(sectionOf(database, "sqlite").db_path));
      setRedisMaxConnections(asNumber(redis.max_connections, 20));
      setRedisHost(asString(redis.host));
      setRedisPort(asNumber(redis.port, 6379));
      setRedisDb(asNumber(redis.db, 0));

      const memory = sectionOf(nextSettings, "memory");
      setMemoryBackend(asString(memory.backend, "file"));
      setMemoryTopK(asNumber(memory.top_k, 5));

      const asr = sectionOf(nextSettings, "asr");
      setAsrType(asString(asr.type));
      setAsrBaseUrl(asString(asr.base_url));
      setAsrModel(asString(asr.model));
      setAsrAudioFormat(asString(asr.audio_format, "pcm"));
      setAsrSampleRate(asNumber(asr.sample_rate, 16000));

      const tts = sectionOf(nextSettings, "tts");
      setTtsType(asString(tts.type));
      setTtsBaseUrl(asString(tts.base_url));
      setTtsModel(asString(tts.model));
      setTtsVoice(asString(tts.voice));
      setTtsFormat(asString(tts.format, asString(tts.aformat, "pcm")));
      setTtsSampleRate(asNumber(tts.sample_rate, 16000));
      setTtsChannels(asNumber(tts.channels, 1));
      setTtsVolume(asNumber(tts.volume, 70));
      setTtsSpeechRate(asNumber(tts.speech_rate, 1));
      setTtsPitchRate(asNumber(tts.pitch_rate, 0));

      const embedding = sectionOf(nextSettings, "embedding");
      setEmbeddingModelName(asString(embedding.model_name));
      const embeddingParams = sectionOf(embedding, "params");
      setEmbeddingProvider(supportedProviderValue(TEXT_EMBEDDING_PROVIDER_OPTIONS, inferProviderFromConfig(embedding, embeddingParams)));
      setEmbeddingBaseUrl(asString(embeddingParams.base_url));
      setEmbeddingTimeout(asNumber(embeddingParams.timeout, 60));
      setEmbeddingBatchSize(asNumber(embeddingParams.batch_size, 10));
      setEmbeddingDimensions(asNumber(embeddingParams.dimensions, 0));

      const rerank = sectionOf(nextSettings, "rerank");
      setRerankModelName(asString(rerank.model_name));
      const rerankParams = sectionOf(rerank, "params");
      setRerankProvider(supportedProviderValue(RERANK_PROVIDER_OPTIONS, inferProviderFromConfig(rerank, rerankParams)));
      setRerankBaseUrl(asString(rerankParams.endpoint) || asString(rerankParams.base_url));
      setRerankTimeout(asNumber(rerankParams.timeout, 60));

      const image = sectionOf(nextSettings, "image");
      setImageEmbeddingModelName(asString(image.model_name));
      const imageParams = sectionOf(image, "params");
      setImageEmbeddingProvider(supportedProviderValue(IMAGE_EMBEDDING_PROVIDER_OPTIONS, inferProviderFromConfig(image, imageParams)));
      setImageEmbeddingBaseUrl(asString(imageParams.endpoint) || asString(imageParams.base_url));
      setImageEmbeddingApiFormat(asString(imageParams.api_format));
      setImageEmbeddingDim(asNumber(imageParams.embedding_dim, 2048));
      setImageEmbeddingDimension(asNumber(imageParams.dimension, 0));
      setImageEmbeddingTimeout(asNumber(imageParams.timeout, 60));

      const channels = sectionOf(nextSettings, "channels");
      const email = sectionOf(channels, "email");
      setEmailEnabled(asBoolean(email.enabled));
      setEmailHost(asString(email.host));
      setEmailPort(asNumber(email.port, 465));
      setEmailUsername(asString(email.username));
      setEmailFrom(asString(email.from));
      setEmailTo(asString(email.to));
      setEmailUseTls(email.use_tls === undefined ? true : asBoolean(email.use_tls));

      const wechat = sectionOf(channels, "wechat");
      setWechatEnabled(asBoolean(wechat.enabled));
      setWechatPluginName(asString(wechat.plugin_name, "clawbot"));
      setWechatBindUrl(asString(wechat.bind_url, "https://ilinkai.weixin.qq.com"));
      setWechatBaseUrl(asString(wechat.base_url, "https://ilinkai.weixin.qq.com"));
      setWechatBotId(asString(wechat.bot_id));

      const theme = sectionOf(nextSettings, "theme");
      setThemeMode(asString(theme.mode, "light"));
      setThemePreset(normalizeThemePresetKey(theme.theme_preset));
      setAccentColor(asString(theme.accent_color, "#2266d6"));

      const brand = sectionOf(nextSettings, "brand");
      setBrandName(asString(brand.name, "TASI Agents"));
      setBrandShortName(asString(brand.short_name, "TASI"));
      setBrandLogoText(asString(brand.logo_text, "TA"));
      setBrandLogoUrl(asString(brand.logo_url));
      const legacyTagline = asString(brand.tagline);
      setBrandTaglineZh(asString(brand.tagline_zh, legacyTagline || "智能体空间"));
      setBrandTaglineEn(asString(brand.tagline_en, legacyTagline || "WORKSPACE"));

      const knowledgeBase = sectionOf(nextSettings, "knowledge_base");
      const knowledgeDb = sectionOf(knowledgeBase, "db");
      const retrieval = sectionOf(knowledgeBase, "retrieval");
      setKbServerUrl(asString(knowledgeBase.server_url));
      setKbDbType(asString(knowledgeDb.type, "file") === "elasticsearch" ? "elastic_search" : asString(knowledgeDb.type, "file"));
      setKbDbPersistDirectory(asString(knowledgeDb.persist_directory));
      setKbDbUrl(asString(knowledgeDb.url));
      setKbDbUsername(asString(knowledgeDb.username));
      setKbRetrievalType(asString(retrieval.type, "rt_hybrid"));
      setKbTopK(asNumber(retrieval.top_k, 3));
      setKbThreshold(asNumber(retrieval.threshold, 0.1));

      const document = sectionOf(nextSettings, "document");
      const imageCaption = sectionOf(document, "image_caption");
      const imageCaptionParams = sectionOf(imageCaption, "params");
      setImageCaptionEnabled(asBoolean(imageCaption.enabled));
      setImageCaptionSource(asString(imageCaption.source, "auto"));
      setImageCaptionModelName(asString(imageCaption.model_name));
      setImageCaptionProvider(supportedProviderValue(IMAGE_CAPTION_PROVIDER_OPTIONS, inferProviderFromConfig(imageCaption, imageCaptionParams)));
      setImageCaptionBaseUrl(asString(imageCaptionParams.endpoint) || asString(imageCaptionParams.base_url));
      setImageCaptionTimeout(asNumber(imageCaptionParams.timeout, 60));
      setImageCaptionTemperature(asNumber(imageCaptionParams.temperature, 0.1));
      setImageCaptionMaxTokens(asNumber(imageCaptionParams.max_tokens, 512));
      setImageCaptionDisableThinking(imageCaptionParams.enable_thinking === undefined ? true : !asBoolean(imageCaptionParams.enable_thinking));
      setImageCaptionParserJsonMaxChars(asNumber(imageCaptionParams.parser_json_max_chars, 1200));
      setImageCaptionPrompt(asString(imageCaptionParams.prompt));
      const parser = sectionOf(document, "parser");
      const paddleocr = sectionOf(parser, "paddleocr");
      setDocParserType(asDocumentParserType(parser.type || parser.name));
      const mineru = sectionOf(parser, "mineru");
      setDocParserBackend(asMinerUBackend(mineru.backend));
      setDocMineruServerUrl(asString(mineru.server_url, "http://127.0.0.1:30000"));
      const paddleOcrMode = inferPaddleOcrMode(paddleocr);
      setDocPaddleOcrMode(paddleOcrMode);
      setDocPaddleOcrBackend(PADDLEOCR_SERVER_BACKENDS.includes(asString(paddleocr.vl_rec_backend)) ? asString(paddleocr.vl_rec_backend) : "vllm-server");
      setDocPaddleOcrServerUrl(asString(paddleocr.vl_rec_server_url));
      setDocPaddleOcrApiModelName(firstNonEmptyString(paddleocr.vl_rec_api_model_name, paddleocr.vl_rec_model_name, "PaddleOCR-VL-0.9B"));
      setDocPaddleOcrLocalModelName(firstNonEmptyString(paddleocr.vl_rec_model_name, "PaddleOCR-VL-0.9B"));
      setDocPaddleOcrMaxConcurrency(asString(paddleocr.vl_rec_max_concurrency));
      setDocPaddleOcrDevice(asString(paddleocr.device));
      setDocPaddleOcrPipelineVersion(asString(paddleocr.pipeline_version));
      setDocPaddleOcrModelDir(asString(paddleocr.vl_rec_model_dir));
      setDocPaddleOcrLayoutModelDir(asString(paddleocr.layout_detection_model_dir));
      setDocPaddleOcrRequireLocalModels(asBoolean(paddleocr.require_local_models));
      setDocPaddleOcrIdleTimeout(asNumber(paddleocr.idle_timeout_seconds, 300));
      setDocPaddleOcrUseLayoutDetection(paddleocr.use_layout_detection === undefined ? true : asBoolean(paddleocr.use_layout_detection));
      setDocPaddleOcrUseDocOrientationClassify(asBoolean(paddleocr.use_doc_orientation_classify));
      setDocPaddleOcrUseDocUnwarping(asBoolean(paddleocr.use_doc_unwarping));
      setDocPaddleOcrUseChartRecognition(asBoolean(paddleocr.use_chart_recognition));
      setDocPaddleOcrUseSealRecognition(asBoolean(paddleocr.use_seal_recognition));
      setDocPaddleOcrUseOcrForImageBlock(asBoolean(paddleocr.use_ocr_for_image_block));
      setDocPaddleOcrExtraArgs(formatExtraArgs(paddleocr.extra_args));
      setDocStoreMode(asString(document.doc_store_mode, "local"));
      setDocChunkMode(asDocumentChunkMode(document.chunk_mode));
      setDocEngineFileSize(asNumber(document.engine_file_size, 1073741824));
      setDocEnginePageSize(asNumber(document.engine_page_size, 9999));
      setDocMaxPageSize(asNumber(document.max_page_size, 100));
      setDocMarkerEngineBs(asNumber(document.marker_engine_bs, 4));
      setDocPicWidth(asNumber(document.pic_width, 336));
      setSettingsLoaded(true);
    } catch (e) {
      setError(String(e));
      setSettings({});
      setSelectedModelName("");
    }
  }, [api, userId]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  useEffect(() => {
    const config = llms[selectedModelName] || {};
    setNewModelName(selectedModelName);
    setVendor(asString(config.vendor, asString(config.provider, "openai")));
    setBaseUrl(asString(config.base_url));
    setApiKey("");
    setSupportsResponseFormat(asBoolean(config.supports_response_format));
    setRetryWithoutResponseFormatOnTimeout(asBoolean(config.retry_without_response_format_on_timeout));
  }, [llms, selectedModelName]);

  useEffect(() => {
    const config = liveModels[selectedLiveModelName] || {};
    setNewLiveModelName(selectedLiveModelName);
    setLiveVendor(asString(config.vendor, asString(config.provider, "openai")));
    setLiveBaseUrl(asString(config.base_url));
    setLiveApiKey("");
    setLiveSupportsResponseFormat(asBoolean(config.supports_response_format));
    setLiveRetryWithoutResponseFormatOnTimeout(asBoolean(config.retry_without_response_format_on_timeout));
  }, [liveModels, selectedLiveModelName]);

  useEffect(() => {
    if (!settingsLoaded) {
      return;
    }
    const previewTheme = {
      mode: themeMode,
      theme_preset: themePreset,
      accent_color: accentColor,
      density: "comfortable",
    };
    applyThemeConfig(previewTheme);
    onThemeChange?.(previewTheme);
  }, [accentColor, onThemeChange, themeMode, themePreset]);

  const saveSettings = async (nextSettings: Record<string, unknown>, message: string): Promise<boolean> => {
    setError("");
    setNotice("");
    try {
      const writableSettings = isAdmin ? nextSettings : Object.fromEntries(
        Object.entries(nextSettings).filter(([key]) => key === "theme" || key === "channels"),
      );
      const result = await api.updateSettings(userId, writableSettings);
      if (result.result_code !== 0) {
        throw new Error(result.result_message || tr("Save failed", "保存失败"));
      }
      if (result.settings) setSettings(result.settings);
      await refresh();
      setNotice(message);
      return true;
    } catch (e) {
      setError(`${tr("Save failed", "保存失败")}: ${String(e)}`);
      return false;
    }
  };

  const clearConfiguredValue = async (path: string[]): Promise<void> => {
    try {
      await api.updateSettings(userId, {}, [path]);
      await refresh();
      setNotice(tr("Stored value cleared", "已清除保存的值"));
    } catch { setError(tr("Could not clear the stored value", "无法清除保存的值")); }
  };

  const secretInput = (value: string, onChange: (value: string) => void, path: string[]): JSX.Element => {
    const section = path.slice(0, -1).reduce<Record<string, unknown>>((current, key) => sectionOf(current, key), settings);
    const configured = asBoolean(section[`${path[path.length - 1]}_configured`]);
    return <span>
      <input type="password" autoComplete="new-password" value={value} onChange={(event) => onChange(event.target.value)}
        placeholder={configured ? tr("Configured; leave blank to keep", "已配置，留空保持原值") : tr("Not configured", "未配置")} />
      {configured && <button type="button" onClick={() => void clearConfiguredValue(path)}>{tr("Clear", "清除")}</button>}
    </span>;
  };

  const extraFields = (path: string[], fields: SettingField[], placeholder?: string): JSX.Element => {
    const section = path.reduce<Record<string, unknown>>((current, key) => sectionOf(current, key), settings);
    return <div className="settings-form-grid">
      {fields.map(field => {
        const fieldPath = [...path, field.key];
        const id = JSON.stringify(fieldPath);
        const saved = section[field.key] ?? field.fallback ?? "";
        const edit = (value: string | boolean) => setExtraDrafts(previous => ({ ...previous, [id]: value }));
        const protectedValue = field.kind === "object" || field.kind === "secret";
        const value = extraDrafts[id] ?? (protectedValue ? "" : saved);
        const label = tr(field.en, field.zh);
        if (field.kind === "boolean") return <label key={id} className="checkbox-line">
          <input type="checkbox" checked={value === true || value === "true"} onChange={event => edit(event.target.checked)} />
          {label}
        </label>;
        return <label key={id} className={field.kind === "object" ? "wide-field" : undefined}>
          {label}
          {field.kind === "secret" ? secretInput(String(value), edit, fieldPath)
            : field.kind === "object" ? <>
              <textarea value={String(value)} autoComplete="off" onChange={event => edit(event.target.value)}
                placeholder={field.kind === "object" && section[`${field.key}_configured`]
                  ? tr("Configured; leave blank to keep", "已配置，留空保持原值") : undefined} />
              {field.kind === "object" && Boolean(section[`${field.key}_configured`]) && <button type="button"
                onClick={() => void clearConfiguredValue(fieldPath)}>{tr("Clear", "清除")}</button>}
            </> : <input type={field.kind === "number" ? "number" : "text"} value={String(value)}
              min={field.min} max={field.max} step={field.integer ? 1 : field.kind === "number" ? "any" : undefined}
              placeholder={placeholder}
              onChange={event => edit(event.target.value)} />}
        </label>;
      })}
    </div>;
  };

  const extraPatch = (path: string[], fields: SettingField[], clearBlank = false): Record<string, unknown> | undefined => {
    const result: Record<string, unknown> = {};
    for (const field of fields) {
      const draft = extraDrafts[JSON.stringify([...path, field.key])];
      if (draft === undefined) continue;
      try {
        const value = parseSettingsField(field, draft);
        if (value !== undefined || clearBlank) result[field.key] = value;
      } catch {
        setError(`${tr("Invalid value", "配置格式有误")} · ${tr(field.en, field.zh)}`);
        return undefined;
      }
    }
    return result;
  };

  const generationSettings = (section: "llms" | "live_models", selected: string, target: string) => {
    const draft = extraPatch([section, selected, "generation"], generationFields, true);
    if (!draft) return undefined;
    const models = sectionOf(settings, section);
    return {
      ...sectionOf(sectionOf(models, selected), "generation"),
      ...sectionOf(sectionOf(models, target), "generation"),
      ...draft,
    };
  };

  const generationForm = (section: "llms" | "live_models", model: string): JSX.Element => (
    <div className="settings-subsection settings-divider settings-generation">
      <h4>{tr("Generation parameters", "生成参数")}</h4>
      <p className="muted">{tr("Leave a field blank to use the model's default configuration.", "留空使用模型默认配置。")}</p>
      {extraFields([section, model, "generation"], generationFields, tr("Default", "默认"))}
    </div>
  );

  const saveExtras = async (section: string, fields: SettingField[], message: string): Promise<void> => {
    const patch = extraPatch([section], fields);
    if (!patch || !Object.keys(patch).length) return;
    await saveSettings({ [section]: section === "startup" ? patch : { ...sectionOf(settings, section), ...patch } }, message);
  };

  const refreshProfile = useCallback(async () => {
    setProfileError("");
    try {
      const result = await api.getUserProfile(userId);
      const user = result.user;
      setProfileUsername(user.username || user.user_id);
      setProfilePhone(user.phone || "");
      onAuthChange({
        user_id: user.user_id,
        username: user.username || user.user_id,
        role: user.role === "admin" ? "admin" : "user",
        phone: user.phone || "",
      });
    } catch (e) {
      setProfileError(String(e));
    }
  }, [api, onAuthChange, userId]);

  const refreshUsers = useCallback(async () => {
    if (!isAdmin) {
      return;
    }
    try {
      const result = await api.listUsers(userId);
      setAdminUsers(result.users || []);
      setAllowedPhones(result.allowed_phones || []);
    } catch (e) {
      setError(String(e));
    }
  }, [api, isAdmin, userId]);

  useEffect(() => {
    if (activeTab === "profile") {
      void refreshProfile();
    }
    if (activeTab === "users") {
      void refreshUsers();
    }
  }, [activeTab, refreshProfile, refreshUsers]);

  const saveProfile = async (): Promise<void> => {
    setError("");
    setNotice("");
    if (newPassword && newPassword !== confirmPassword) {
      setError(tr("New passwords do not match", "两次输入的新密码不一致"));
      return;
    }
    try {
      const result = await api.updateUserProfile(userId, {
        username: profileUsername.trim(),
        currentPassword,
        newPassword,
      });
      const user = result.user;
      onAuthChange({
        user_id: user.user_id,
        username: user.username || user.user_id,
        role: user.role === "admin" ? "admin" : "user",
        phone: user.phone || "",
      });
      if (newPassword) window.dispatchEvent(new Event("tasi:unauthorized"));
      setCurrentPassword("");
      setNewPassword("");
      setConfirmPassword("");
      setNotice(tr("Profile saved", "个人信息已保存"));
    } catch (e) {
      setError(`${tr("Save failed", "保存失败")}: ${String(e)}`);
    }
  };

  const addUserPhone = async (): Promise<void> => {
    setError("");
    setNotice("");
    try {
      const result = await api.addUserPhone(userId, newUserPhone.trim());
      setAdminUsers(result.users || []);
      setAllowedPhones(result.allowed_phones || []);
      setNewUserPhone("");
      setNotice(tr("Phone added", "手机号已添加"));
    } catch (e) {
      setError(`${tr("Save failed", "保存失败")}: ${String(e)}`);
    }
  };

  const deleteUser = async (targetUserId: string): Promise<void> => {
    setError("");
    setNotice("");
    try {
      const result = await api.deleteUser(userId, targetUserId);
      setAdminUsers(result.users || []);
      setAllowedPhones(result.allowed_phones || []);
      setNotice(tr("User deleted", "用户已删除"));
    } catch (e) {
      setError(`${tr("Delete failed", "删除失败")}: ${String(e)}`);
    }
  };

  const updateNewModelName = (value: string): void => {
    setNewModelName(value);
  };

  const updateNewLiveModelName = (value: string): void => {
    setNewLiveModelName(value);
  };

  const saveService = async (): Promise<void> => {
    const database: Record<string, unknown> = {
      ...sectionOf(settings, "database"),
      type: databaseType,
    };
    if (databaseType === "redis") {
      database.redis = {
        ...sectionOf(sectionOf(settings, "database"), "redis"),
        host: redisHost.trim(),
        port: redisPort,
        db: redisDb,
        password: redisPassword,
        max_connections: redisMaxConnections,
      };
      delete database.sqlite;
    } else {
      database.sqlite = { ...sectionOf(sectionOf(settings, "database"), "sqlite"), db_path: sqlitePath.trim() };
      delete database.redis;
    }

    const nextSettings = {
      workspace: {
        ...sectionOf(settings, "workspace"),
        base_path: workspaceBasePath.trim(),
      },
      log: {
        ...sectionOf(settings, "log"),
        log_level: logLevel.trim() || "DEBUG",
        log_path: logPath.trim(),
      },
      database,
      memory: {
        ...sectionOf(settings, "memory"),
        backend: memoryBackend.trim() || "file",
        top_k: memoryTopK,
      },
      webui: {
        ...sectionOf(settings, "webui"),
        host: host.trim() || "127.0.0.1",
        port,
        user_id: userId.trim() || "111111",
      },
    };
    const saved = await saveSettings(nextSettings, tr("Service settings saved. Database changes apply after restart.",
      "服务设置已保存。数据库连接的改动将在重启后生效。"));
    if (saved) {
      onSaveDefaults();
    }
  };

  const saveModel = async (): Promise<void> => {
    const modelName = newModelName.trim() || selectedModelName.trim();
    if (!modelName) {
      setError(tr("Enter a model name first", "请先输入模型名"));
      return;
    }
    const generation = generationSettings("llms", selectedModelName, modelName);
    if (!generation) return;
    const configured = llms[selectedModelName] || {};
    const model = withoutLegacyModelFields({
      ...(selectedModelName ? llms[selectedModelName] || {} : {}),
      ...(llms[modelName] || {}),
      provider: configured.provider && configured.provider !== configured.vendor ? configured.provider : vendor.trim() || "openai",
      vendor: vendor.trim() || "openai",
      base_url: baseUrl.trim(),
      api_key: apiKey.trim(),
      supports_response_format: supportsResponseFormat,
      retry_without_response_format_on_timeout: retryWithoutResponseFormatOnTimeout,
      generation,
    });
    const nextLlms = { ...llms, [modelName]: model };
    const nextDefaultModel = modelName;
    const saved = await saveSettings(
      { llms: nextLlms, default_llm: nextDefaultModel },
      tr("Model settings saved", "模型设置已保存"),
    );
    if (saved) {
      setSelectedModelName(modelName);
      setDefaultModel(nextDefaultModel);
      setNewModelName(modelName);
    }
  };

  const removeModel = async (): Promise<void> => {
    if (!selectedModelName) {
      return;
    }
    const nextLlms = { ...llms };
    delete nextLlms[selectedModelName];
    const nextNames = Object.keys(nextLlms);
    const nextDefaultModel = defaultModel === selectedModelName ? nextNames[0] || "" : defaultModel;
    const removedName = selectedModelName;
    const saved = await saveSettings(
      { llms: nextLlms, default_llm: nextDefaultModel },
      tr("Model deleted", "模型已删除"),
    );
    if (saved) {
      setSelectedModelName(nextNames[0] || "");
      setDefaultModel(nextDefaultModel);
      if (removedName === newModelName) {
        setNewModelName("");
      }
    }
  };

  const saveLiveModel = async (): Promise<void> => {
    const modelName = newLiveModelName.trim() || selectedLiveModelName.trim();
    if (!modelName) {
      setError(tr("Enter a model name first", "请先输入模型名"));
      return;
    }
    const generation = generationSettings("live_models", selectedLiveModelName, modelName);
    if (!generation) return;
    const configured = liveModels[selectedLiveModelName] || {};
    const model = withoutLegacyModelFields({
      ...(selectedLiveModelName ? liveModels[selectedLiveModelName] || {} : {}),
      ...(liveModels[modelName] || {}),
      provider: configured.provider && configured.provider !== configured.vendor ? configured.provider : liveVendor.trim() || "openai",
      vendor: liveVendor.trim() || "openai",
      base_url: liveBaseUrl.trim(),
      api_key: liveApiKey.trim(),
      supports_response_format: liveSupportsResponseFormat,
      retry_without_response_format_on_timeout: liveRetryWithoutResponseFormatOnTimeout,
      generation,
    });
    const nextLiveModels = { ...liveModels, [modelName]: model };
    const nextDefaultLiveModel = modelName;
    const saved = await saveSettings(
      {
        live_models: nextLiveModels,
        default_live_model: nextDefaultLiveModel,
      },
      tr("Live model settings saved", "Live 模型设置已保存"),
    );
    if (saved) {
      setSelectedLiveModelName(modelName);
      setDefaultLiveModel(nextDefaultLiveModel);
      setNewLiveModelName(modelName);
    }
  };

  const removeLiveModel = async (): Promise<void> => {
    if (!selectedLiveModelName) {
      return;
    }
    const nextLiveModels = { ...liveModels };
    delete nextLiveModels[selectedLiveModelName];
    const nextNames = Object.keys(nextLiveModels);
    const nextDefaultLiveModel = defaultLiveModel === selectedLiveModelName ? nextNames[0] || "" : defaultLiveModel;
    const removedName = selectedLiveModelName;
    const saved = await saveSettings(
      {
        live_models: nextLiveModels,
        default_live_model: nextDefaultLiveModel,
      },
      tr("Live model deleted", "Live 模型已删除"),
    );
    if (saved) {
      setSelectedLiveModelName(nextNames[0] || "");
      setDefaultLiveModel(nextDefaultLiveModel);
      if (removedName === newLiveModelName) {
        setNewLiveModelName("");
      }
    }
  };

  const saveAsrModel = async (): Promise<void> => {
    await saveSettings(
      {
        ...settings,
        asr: {
          ...sectionOf(settings, "asr"),
          type: asrType.trim(),
          base_url: asrBaseUrl.trim(),
          api_key: asrApiKey.trim(),
          model: asrModel.trim(),
          audio_format: asrAudioFormat.trim() || "pcm",
          sample_rate: asrSampleRate,
        },
      },
      tr("ASR model settings saved", "ASR 模型设置已保存"),
    );
  };

  const saveTtsModel = async (): Promise<void> => {
    const audioFormat = ttsFormat.trim() || "pcm";
    const advanced = extraPatch(["tts"], audioFields);
    if (!advanced) return;
    await saveSettings(
      {
        tts: {
          ...sectionOf(settings, "tts"),
          type: ttsType.trim(),
          base_url: ttsBaseUrl.trim(),
          api_key: ttsApiKey.trim(),
          model: ttsModel.trim(),
          voice: ttsVoice.trim(),
          format: audioFormat,
          sample_rate: ttsSampleRate,
          channels: ttsChannels,
          volume: ttsVolume,
          speech_rate: ttsSpeechRate,
          pitch_rate: ttsPitchRate,
          ...advanced,
        },
      },
      tr("TTS model settings saved", "TTS 模型设置已保存"),
    );
  };

  const saveTextEmbeddingModel = async (): Promise<void> => {
    const advanced = extraPatch(["embedding"], providerExtraFields);
    if (!advanced) return;
    const currentEmbedding = sectionOf(settings, "embedding");
    const embeddingUrl = splitConfiguredUrl(embeddingBaseUrl, "embedding");
    const nextEmbedding: Record<string, unknown> = {
      ...currentEmbedding,
      ...advanced,
      provider: embeddingProvider.trim() || "openai",
      vendor: embeddingProvider.trim() || "openai",
      model_name: embeddingModelName.trim(),
      params: {
        ...sectionOf(currentEmbedding, "params"),
        provider: embeddingProvider.trim() || "openai",
        vendor: embeddingProvider.trim() || "openai",
        base_url: embeddingUrl.base_url,
        endpoint: embeddingUrl.endpoint,
        api_key: embeddingApiKey.trim(),
        timeout: embeddingTimeout,
        batch_size: embeddingBatchSize,
        dimensions: embeddingDimensions,
      },
    };

    await saveSettings(
      {
        embedding: nextEmbedding,
      },
      tr("Text embedding settings saved", "文本 Embedding 设置已保存"),
    );
  };

  const saveRerankModel = async (): Promise<void> => {
    const advanced = extraPatch(["rerank"], providerExtraFields);
    if (!advanced) return;
    const currentRerank = sectionOf(settings, "rerank");
    const rerankUrl = splitConfiguredUrl(rerankBaseUrl, "rerank");
    const nextRerank: Record<string, unknown> = {
      ...currentRerank,
      ...advanced,
      provider: rerankProvider.trim() || "openai",
      vendor: rerankProvider.trim() || "openai",
      model_name: rerankModelName.trim(),
      params: {
        ...sectionOf(currentRerank, "params"),
        provider: rerankProvider.trim() || "openai",
        vendor: rerankProvider.trim() || "openai",
        base_url: rerankUrl.base_url,
        endpoint: rerankUrl.endpoint,
        api_key: rerankApiKey.trim(),
        timeout: rerankTimeout,
      },
    };

    await saveSettings(
      {
        rerank: nextRerank,
      },
      tr("Rerank settings saved", "Rerank 模型设置已保存"),
    );
  };

  const saveImageEmbeddingModel = async (): Promise<void> => {
    const advanced = extraPatch(["image"], providerExtraFields);
    if (!advanced) return;
    const currentImage = sectionOf(settings, "image");
    const imageUrl = splitConfiguredUrl(imageEmbeddingBaseUrl, "imageEmbedding");
    const imageApiFormat = imageEmbeddingApiFormatFor(imageEmbeddingProvider, imageEmbeddingApiFormat);
    const nextImage: Record<string, unknown> = {
      ...currentImage,
      ...advanced,
      provider: imageEmbeddingProvider.trim() || "openai",
      vendor: imageEmbeddingProvider.trim() || "openai",
      model_name: imageEmbeddingModelName.trim(),
      params: {
        ...sectionOf(currentImage, "params"),
        provider: imageEmbeddingProvider.trim() || "openai",
        vendor: imageEmbeddingProvider.trim() || "openai",
        base_url: imageUrl.base_url,
        endpoint: imageUrl.endpoint,
        api_key: imageEmbeddingApiKey.trim(),
        api_format: imageApiFormat,
        embedding_dim: imageEmbeddingDim,
        dimension: imageEmbeddingDimension,
        timeout: imageEmbeddingTimeout,
      },
    };

    await saveSettings(
      {
        image: nextImage,
      },
      tr("Image embedding settings saved", "图片 Embedding 设置已保存"),
    );
  };

  const saveImageCaptionModel = async (): Promise<void> => {
    const currentDocument = sectionOf(settings, "document");
    const currentImageCaption = sectionOf(currentDocument, "image_caption");
    const captionUrl = splitConfiguredUrl(imageCaptionBaseUrl, "caption");
    const nextDocument: Record<string, unknown> = {
      ...currentDocument,
      image_caption: {
        ...currentImageCaption,
        provider: imageCaptionProvider.trim() || "openai",
        vendor: imageCaptionProvider.trim() || "openai",
        enabled: imageCaptionEnabled,
        source: imageCaptionSource.trim() || "auto",
        model_name: imageCaptionModelName.trim(),
        params: {
          ...sectionOf(currentImageCaption, "params"),
          provider: imageCaptionProvider.trim() || "openai",
          vendor: imageCaptionProvider.trim() || "openai",
          base_url: captionUrl.base_url,
          endpoint: captionUrl.endpoint,
          api_key: imageCaptionApiKey.trim(),
          timeout: positiveNumber(imageCaptionTimeout, 60),
          temperature: imageCaptionTemperature,
          max_tokens: imageCaptionMaxTokens,
          enable_thinking: !imageCaptionDisableThinking,
          parser_json_max_chars: imageCaptionParserJsonMaxChars,
          prompt: imageCaptionPrompt,
        },
      },
    };

    await saveSettings(
      {
        ...settings,
        document: nextDocument,
      },
      tr("Image caption settings saved", "图片 Caption 模型设置已保存"),
    );
  };

  const saveChannels = async (): Promise<void> => {
    const currentChannels = sectionOf(settings, "channels");
    await saveSettings(
      {
        ...settings,
        channels: {
          ...currentChannels,
          email: {
            ...sectionOf(currentChannels, "email"),
            enabled: emailEnabled,
            host: emailHost.trim(),
            port: emailPort,
            username: emailUsername.trim(),
            password: emailPassword,
            from: emailFrom.trim(),
            to: emailTo.trim(),
            use_tls: emailUseTls,
          },
          wechat: {
            ...sectionOf(currentChannels, "wechat"),
            enabled: wechatEnabled,
            plugin_name: wechatPluginName.trim() || "clawbot",
            bind_url: wechatBindUrl.trim() || "https://ilinkai.weixin.qq.com",
            base_url: wechatBaseUrl.trim() || "https://ilinkai.weixin.qq.com",
            bot_token: wechatBotToken.trim(),
            bot_id: wechatBotId.trim(),
            session_id: wechatSessionId.trim(),
          },
        },
      },
      tr("Channel settings saved", "通道设置已保存"),
    );
  };

  const saveKnowledgeBase = async (): Promise<void> => {
    const advanced = extraPatch(["knowledge_base"], kbConnectionFields);
    if (!advanced) return;
    await saveSettings(
      {
        knowledge_base: {
          ...sectionOf(settings, "knowledge_base"),
          ...advanced,
          server_url: kbServerUrl.trim(),
          db: {
            ...sectionOf(sectionOf(settings, "knowledge_base"), "db"),
            type: kbDbType.trim() || "file",
            persist_directory: kbDbPersistDirectory.trim(),
            url: kbDbUrl.trim(),
            key: kbDbKey.trim(),
            username: kbDbUsername.trim(),
            password: kbDbPassword,
          },
          retrieval: {
            ...sectionOf(sectionOf(settings, "knowledge_base"), "retrieval"),
            type: kbRetrievalType.trim() || "rt_hybrid",
            top_k: kbTopK,
            threshold: kbThreshold,
          },
        },
      },
      tr("Knowledge base settings saved", "知识库设置已保存"),
    );
  };

  const saveDocumentParsing = async (): Promise<void> => {
    const advanced = extraPatch(["document"], documentFields);
    const parserFields = extraPatch(["document", "parser"], documentParserFields);
    const parserAdvanced = extraPatch(["document", "parser", "paddleocr"], ocrFields);
    if (!advanced || !parserFields || !parserAdvanced) return;
    const currentDocument = sectionOf(settings, "document");
    const currentParser = sectionOf(currentDocument, "parser");
    const mineruBackend = asMinerUBackend(docParserBackend);
    const parserType = asDocumentParserType(docParserType);
    const paddleOcrMode = asPaddleOcrMode(docPaddleOcrMode);
    const paddleOcrBackend = docPaddleOcrBackend.trim() || "vllm-server";
    const paddleOcrApiModelName = docPaddleOcrApiModelName.trim() || "PaddleOCR-VL-0.9B";
    const paddleOcrLocalModelName = docPaddleOcrLocalModelName.trim() || "PaddleOCR-VL-0.9B";
    await saveSettings(
      {
        document: {
          ...currentDocument,
          ...advanced,
          parser: {
            ...currentParser,
            ...parserFields,
            type: parserType,
            mineru: {
              ...sectionOf(currentParser, "mineru"),
              backend: mineruBackend,
              server_url: mineruBackend === "vlm-http-client" ? docMineruServerUrl.trim() || "http://127.0.0.1:30000" : "",
            },
            paddleocr: {
              ...sectionOf(currentParser, "paddleocr"),
              ...parserAdvanced,
              mode: paddleOcrMode,
              vl_rec_backend: paddleOcrMode === "server" ? paddleOcrBackend : "",
              vl_rec_server_url: paddleOcrMode === "server" ? docPaddleOcrServerUrl.trim() : "",
              vl_rec_model_name: paddleOcrMode === "local" ? paddleOcrLocalModelName : "",
              vl_rec_api_model_name: paddleOcrMode === "server" ? paddleOcrApiModelName : "",
              vl_rec_api_key: paddleOcrMode === "server" ? docPaddleOcrApiKey.trim() : "",
              vl_rec_max_concurrency: paddleOcrMode === "server" ? docPaddleOcrMaxConcurrency.trim() : "",
              device: docPaddleOcrDevice.trim(),
              pipeline_version: docPaddleOcrPipelineVersion.trim(),
              vl_rec_model_dir: docPaddleOcrModelDir.trim(),
              layout_detection_model_dir: docPaddleOcrLayoutModelDir.trim(),
              require_local_models: docPaddleOcrRequireLocalModels,
              idle_timeout_seconds: docPaddleOcrIdleTimeout,
              use_layout_detection: docPaddleOcrUseLayoutDetection,
              use_doc_orientation_classify: docPaddleOcrUseDocOrientationClassify,
              use_doc_unwarping: docPaddleOcrUseDocUnwarping,
              use_chart_recognition: docPaddleOcrUseChartRecognition,
              use_seal_recognition: docPaddleOcrUseSealRecognition,
              use_ocr_for_image_block: docPaddleOcrUseOcrForImageBlock,
              extra_args: docPaddleOcrExtraArgs.trim(),
            },
          },
          doc_store_mode: docStoreMode.trim() || "local",
          chunk_mode: docChunkMode,
          engine_file_size: docEngineFileSize,
          engine_page_size: docEnginePageSize,
          max_page_size: docMaxPageSize,
          marker_engine_bs: docMarkerEngineBs,
          pic_width: docPicWidth,
        },
      },
      tr("Document parsing settings saved", "文档解析设置已保存"),
    );
  };

  const saveTheme = async (): Promise<void> => {
    const nextTheme = {
      ...sectionOf(settings, "theme"),
      mode: themeMode,
      theme_preset: themePreset,
      accent_color: accentColor,
      density: "comfortable",
    };
    const saved = await saveSettings(
      {
        ...settings,
        theme: nextTheme,
      },
      tr("Theme settings saved", "主题设置已保存"),
    );
    if (saved) {
      onThemeChange?.(nextTheme);
    }
  };

  const handleBrandLogoUpload = (event: ChangeEvent<HTMLInputElement>): void => {
    const file = event.target.files?.[0];
    if (!file) {
      return;
    }
    if (!file.type.startsWith("image/")) {
      setError(tr("Please select an image file.", "请选择图片文件。"));
      event.target.value = "";
      return;
    }
    const reader = new FileReader();
    reader.onload = () => {
      setBrandLogoUrl(typeof reader.result === "string" ? reader.result : "");
    };
    reader.onerror = () => {
      setError(tr("Failed to read logo image.", "Logo 图片读取失败。"));
    };
    reader.readAsDataURL(file);
    event.target.value = "";
  };

  const saveBrand = async (): Promise<void> => {
    const nextBrand = {
      ...sectionOf(settings, "brand"),
      name: brandName.trim() || "TASI Agents",
      short_name: brandShortName.trim() || brandName.trim() || "TASI",
      logo_text: (brandLogoText.trim() || "TA").slice(0, 4),
      logo_url: brandLogoUrl.trim(),
      tagline_zh: brandTaglineZh.trim() || "智能体空间",
      tagline_en: brandTaglineEn.trim() || "WORKSPACE",
    };
    const saved = await saveSettings(
      {
        ...settings,
        brand: nextBrand,
      },
      tr("Brand settings saved", "品牌设置已保存"),
    );
    if (saved) {
      onBrandChange?.(nextBrand);
    }
  };

  const modelSave: { run: () => Promise<void>; disabled?: boolean } = ({
    llm: { run: saveModel, disabled: !newModelName.trim() },
    live: { run: saveLiveModel, disabled: !newLiveModelName.trim() },
    asr: { run: saveAsrModel },
    tts: { run: saveTtsModel },
    embedding: { run: saveTextEmbeddingModel },
    rerank: { run: saveRerankModel },
    imageEmbedding: { run: saveImageEmbeddingModel },
    imageCaption: { run: saveImageCaptionModel },
  })[modelTab];

  const tabs: Array<{ key: SettingsTab; label: string }> = [
    { key: "profile", label: tr("Profile", "个人信息") },
    { key: "personalization", label: tr("User Profile", "用户画像") },
    { key: "model", label: tr("Models", "模型") },
    { key: "knowledge", label: tr("Knowledge Base", "知识库") },
    { key: "document", label: tr("Document Parsing", "文档解析") },
    { key: "channel", label: tr("Channels", "通道") },
    { key: "service", label: tr("Service", "服务") },
    { key: "users", label: tr("Users", "用户列表") },
    { key: "brand", label: tr("Brand", "品牌") },
    { key: "theme", label: tr("Theme", "主题") },
  ];

  const visibleTabs = isAdmin ? tabs : tabs.filter((tab) => ["profile", "personalization", "channel", "theme"].includes(tab.key));

  useEffect(() => {
    if (!visibleTabs.some((tab) => tab.key === activeTab)) {
      setActiveTab(visibleTabs[0]?.key ?? "channel");
    }
  }, [activeTab, visibleTabs]);

  return (
    <div className="settings-page">
      <div className="skill-tabs settings-tabs">
        {visibleTabs.map((tab) => (
          <button key={tab.key} className={activeTab === tab.key ? "active" : ""} onClick={() => setActiveTab(tab.key)}>
            {tab.label}
          </button>
        ))}
      </div>

      {error && <p className="error-text" role="alert">{error}</p>}
      {notice && <p className="ok-text" role="status">{notice}</p>}

      {activeTab === "personalization" && <PersonalizationSettings key={userId} api={api} tr={tr} />}

      {activeTab === "brand" && (
        <section className="card settings-panel">
          <div className="settings-card-header">
            <h3>{tr("Brand", "品牌")}</h3>
            <div className="settings-header-actions">
              <button type="button" onClick={() => void refresh()}>{tr("Reload", "重新加载")}</button>
              <button type="button" className="btn-primary" onClick={() => void saveBrand()}>
                {tr("Save Brand", "保存品牌")}
              </button>
            </div>
          </div>
          <div className="brand-settings-layout">
            <div className="settings-form-grid single-column">
              <label>
                {tr("Brand Name", "品牌名称")}
                <input value={brandName} onChange={(e) => setBrandName(e.target.value)} placeholder="TASI Agents" />
              </label>
              <label>
                {tr("Short Name", "短名称")}
                <input value={brandShortName} onChange={(e) => setBrandShortName(e.target.value)} placeholder="TASI" />
              </label>
              <label>
                {tr("Logo Text", "Logo 文本")}
                <input maxLength={4} value={brandLogoText} onChange={(e) => setBrandLogoText(e.target.value.toUpperCase())} placeholder="TA" />
              </label>
              <label>
                {tr("Logo Image URL", "Logo 图片 URL")}
                <input value={brandLogoUrl} onChange={(e) => setBrandLogoUrl(e.target.value)} placeholder="https://example.com/logo.png" />
              </label>
              <label>
                {tr("Logo Image", "Logo 图片")}
                <input type="file" accept="image/*" onChange={handleBrandLogoUpload} />
              </label>
              <div className="toolbar-row brand-logo-actions">
                <button type="button" onClick={() => setBrandLogoUrl("")}>
                  {tr("Remove Logo Image", "移除 Logo 图片")}
                </button>
              </div>
              <label>
                {tr("Subtitle Chinese", "副标题中文")}
                <input value={brandTaglineZh} onChange={(e) => setBrandTaglineZh(e.target.value)} placeholder="智能体空间" />
              </label>
              <label>
                {tr("Subtitle English", "副标题英文")}
                <input value={brandTaglineEn} onChange={(e) => setBrandTaglineEn(e.target.value)} placeholder="WORKSPACE" />
              </label>
            </div>
            <div className="brand-preview-panel">
              <span>{tr("Preview", "预览")}</span>
              <div className="brand-preview-card">
                <div className={`logo-icon ${brandLogoUrl.trim() ? "has-image" : ""}`}>
                  {brandLogoUrl.trim() ? <img src={brandLogoUrl.trim()} alt="" /> : (brandLogoText.trim() || "TA").slice(0, 4)}
                </div>
                <div>
                  <strong>{brandName.trim() || "TASI Agents"}</strong>
                  <p>{tr(brandTaglineEn.trim() || "WORKSPACE", brandTaglineZh.trim() || "智能体空间")}</p>
                </div>
              </div>
            </div>
          </div>
        </section>
      )}

      {activeTab === "profile" && (
        <section className="card settings-panel">
          <div className="settings-card-header">
            <h3>{tr("Profile", "个人信息")}</h3>
            <div className="settings-header-actions">
              <button type="button" onClick={() => void refreshProfile()}>{tr("Reload", "重载")}</button>
              <button type="button" className="btn-primary" onClick={() => void saveProfile()}>
                {tr("Save Profile", "保存个人信息")}
              </button>
            </div>
          </div>
          <div className="settings-form-grid">
            <label>
              {tr("User ID", "用户 ID")}
              <input value={userId} readOnly />
            </label>
            <label>
              {tr("Role", "角色")}
              <input value={role === "admin" ? tr("Admin", "管理员") : tr("User", "普通用户")} readOnly />
            </label>
            <label className="wide-field">
              {tr("Username", "用户名")}
              <input value={profileUsername} onChange={(e) => setProfileUsername(e.target.value)} />
            </label>
            <label className="wide-field">
              {tr("Phone", "手机号")}
              <input value={profilePhone} readOnly />
            </label>
            <label>
              {tr("Current Password", "当前密码")}
              <input type="password" value={currentPassword} onChange={(e) => setCurrentPassword(e.target.value)} />
            </label>
            <label>
              {tr("New Password", "新密码")}
              <input type="password" value={newPassword} onChange={(e) => setNewPassword(e.target.value)} />
            </label>
            <label>
              {tr("Confirm Password", "确认密码")}
              <input type="password" value={confirmPassword} onChange={(e) => setConfirmPassword(e.target.value)} />
            </label>
          </div>
          {profileError && <p className="error-text">{profileError}</p>}
        </section>
      )}

      {activeTab === "users" && isAdmin && (
        <section className="card settings-panel">
          <div className="settings-card-header">
            <h3>{tr("Users", "用户列表")}</h3>
            <button onClick={() => void refreshUsers()}>{tr("Reload", "重载")}</button>
          </div>
          <h4>{tr("Registered Users", "已注册用户")}</h4>
          {resetTarget && <ResetPasswordDialog api={api} user={resetTarget} tr={tr}
            onCancel={() => setResetTarget(undefined)}
            onSuccess={() => {
              setNotice(tr(`Password reset for ${resetTarget.user_id}.`, `已重置用户 ${resetTarget.user_id} 的密码。`));
              setResetTarget(undefined);
            }} />}
          <div className="table-like user-admin-table">
            <div className="row table-head">
              <span>{tr("Username", "用户名")}</span>
              <span>{tr("Phone", "手机号")}</span>
              <span>{tr("Role", "角色")}</span>
              <span>{tr("Actions", "操作")}</span>
            </div>
            {adminUsers.map((user) => (
              <div className="row" key={user.user_id}>
                <span>{user.username || user.user_id}</span>
                <span>{user.phone || "-"}</span>
                <span>{user.role === "admin" ? tr("Admin", "管理员") : tr("User", "普通用户")}</span>
                <span className="row-actions">
                  <button type="button" disabled={user.user_id === userId}
                    title={user.user_id === userId ? tr("Change your password in Profile", "请在个人信息中修改自己的密码") : undefined}
                    onClick={() => { setError(""); setNotice(""); setResetTarget(user); }}>
                    {tr("Reset password", "重置密码")}
                  </button>
                  <button className="btn-danger" disabled={user.user_id === userId} onClick={() => void deleteUser(user.user_id)}>
                    {tr("Delete", "删除")}
                  </button>
                </span>
              </div>
            ))}
          </div>
          <h4>{tr("Allowed Phones", "可注册手机号")}</h4>
          <div className="toolbar-row">
            <label>
              {tr("New User Phone", "新增用户手机号")}
              <input value={newUserPhone} onChange={(e) => setNewUserPhone(e.target.value)} />
            </label>
            <button className="btn-primary" onClick={() => void addUserPhone()}>
              {tr("Add Phone", "添加手机号")}
            </button>
          </div>
          <div className="table-like user-admin-table">
            <div className="row table-head">
              <span>{tr("Phone", "手机号")}</span>
              <span>{tr("Status", "状态")}</span>
              <span>{tr("User ID", "用户 ID")}</span>
            </div>
            {allowedPhones.map((phone) => (
              <div className="row" key={phone.phone}>
                <span>{phone.phone}</span>
                <span>{phone.registered_user_id ? tr("Registered", "已注册") : tr("Available", "可注册")}</span>
                <span>{phone.registered_user_id || "-"}</span>
              </div>
            ))}
          </div>
          <div className="settings-subsection settings-divider">
            <div className="settings-section-header">
              <h4>{tr("Initial administrator", "初始管理员")}</h4>
              <div className="settings-header-actions">
                <button type="button" className="btn-primary" onClick={() => void saveExtras("startup", bootstrapAdminFields,
                  tr("Initial administrator settings saved", "初始管理员设置已保存"))}>{tr("Save", "保存")}</button>
              </div>
            </div>
            <p className="muted">{tr("Used when initializing a new database.", "用于新数据库首次初始化。")}</p>
            {extraFields(["startup"], bootstrapAdminFields)}
          </div>
        </section>
      )}

      {activeTab === "service" && (
        <section className="card settings-panel">
          <div className="settings-card-header">
            <h3>{tr("Service", "服务")}</h3>
            <div className="settings-header-actions">
              <button type="button" onClick={() => void refresh()}>{tr("Reload", "重载")}</button>
              <button type="button" className="btn-primary" onClick={() => void saveService()}>
                {tr("Save Service", "保存服务")}
              </button>
            </div>
          </div>
          <div className="settings-subsection">
            <h4>{tr("Workspace and logs", "工作区与日志")}</h4>
          </div>
          <div className="settings-form-grid">
            <label>
              {tr("User ID", "用户 ID")}
              <input value={userId} onChange={(e) => onConnectionChange({ host, port, userId: e.target.value })} />
            </label>
            <label>
              {tr("Workspace Base Path", "工作区基础路径")}
              <input value={workspaceBasePath} onChange={(e) => setWorkspaceBasePath(e.target.value)} />
            </label>
            <label>
              {tr("Log Level", "日志级别")}
              <select value={logLevel} onChange={(e) => setLogLevel(e.target.value)}>
                <option value="DEBUG">DEBUG</option>
                <option value="INFO">INFO</option>
                <option value="WARNING">WARNING</option>
                <option value="ERROR">ERROR</option>
              </select>
            </label>
            <label>
              {tr("Log Directory", "日志目录")}
              <input value={logPath} onChange={event => setLogPath(event.target.value)} />
            </label>
          </div>
          <div className="settings-subsection settings-divider">
            <h4>{tr("Storage and memory", "存储与记忆")}</h4>
          </div>
          <div className="settings-form-grid">
            <label>
              {tr("Database Type", "数据库类型")}
              <select value={databaseType} onChange={(e) => setDatabaseType(e.target.value)}>
                <option value="sqlite">SQLite</option>
                <option value="redis">Redis</option>
              </select>
            </label>
            {databaseType === "redis" && (
              <>
                <label>
                  {tr("Redis Host", "Redis 主机")}
                  <input value={redisHost} onChange={(e) => setRedisHost(e.target.value)} />
                </label>
                <label>
                  {tr("Redis Port", "Redis 端口")}
                  <input type="number" min={1} max={65535} value={redisPort} onChange={(e) => setRedisPort(Number(e.target.value || 6379))} />
                </label>
                <label>
                  {tr("Redis DB", "Redis 数据库")}
                  <input type="number" min={0} value={redisDb} onChange={(e) => setRedisDb(Number(e.target.value || 0))} />
                </label>
                <label>
                  {tr("Redis Password", "Redis 密码")}
                  {secretInput(redisPassword, setRedisPassword, ["database", "redis", "password"])}
                </label>
                <label>
                  {tr("Redis connection limit", "Redis 最大连接数")}
                  <input type="number" min={1} value={redisMaxConnections} onChange={event => setRedisMaxConnections(Number(event.target.value))} />
                </label>
              </>
            )}
            {databaseType === "sqlite" && <label>
              {tr("SQLite database file", "SQLite 数据库文件")}
              <input value={sqlitePath} onChange={event => setSqlitePath(event.target.value)} />
            </label>}
            <label>
              {tr("Memory Backend", "记忆后端")}
              <select value={memoryBackend} onChange={(e) => setMemoryBackend(e.target.value)}>
                <option value="file">{tr("File", "文件")}</option>
                <option value="faiss">FAISS</option>
              </select>
            </label>
            <label>
              {tr("Memory Top K", "记忆 Top K")}
              <input type="number" min={1} value={memoryTopK} onChange={(e) => setMemoryTopK(Number(e.target.value || 5))} />
            </label>
          </div>
          {role === "admin" && <AgentConcurrencySettings api={api} tr={tr} />}
        </section>
      )}

      {activeTab === "model" && (
        <section className="card settings-panel">
          <div className="settings-card-header">
            <h3>{tr("Models", "模型")}</h3>
            <div className="settings-header-actions">
              <button type="button" onClick={() => void refresh()}>{tr("Reload", "重载")}</button>
              <button type="button" className="btn-primary" disabled={modelSave.disabled}
                onClick={() => void modelSave.run()}>{tr("Save Model", "保存模型")}</button>
            </div>
          </div>
          <div className="skill-tabs model-tabs">
            <button className={modelTab === "llm" ? "active" : ""} onClick={() => setModelTab("llm")}>
              {tr("LLM", "大模型")}
            </button>
            <button className={modelTab === "live" ? "active" : ""} onClick={() => setModelTab("live")}>
              {tr("Live Models", "Live 模型")}
            </button>
            <button className={modelTab === "asr" ? "active" : ""} onClick={() => setModelTab("asr")}>
              {tr("ASR", "ASR 模型")}
            </button>
            <button className={modelTab === "tts" ? "active" : ""} onClick={() => setModelTab("tts")}>
              {tr("TTS", "TTS 模型")}
            </button>
            <button className={modelTab === "embedding" ? "active" : ""} onClick={() => setModelTab("embedding")}>
              {tr("Text Embedding", "文本 Embedding")}
            </button>
            <button className={modelTab === "rerank" ? "active" : ""} onClick={() => setModelTab("rerank")}>
              {tr("Rerank", "Rerank 重排")}
            </button>
            <button className={modelTab === "imageEmbedding" ? "active" : ""} onClick={() => setModelTab("imageEmbedding")}>
              {tr("Image Embedding", "图片 Embedding")}
            </button>
            <button className={modelTab === "imageCaption" ? "active" : ""} onClick={() => setModelTab("imageCaption")}>
              {tr("Image Caption", "图片 Caption")}
            </button>
          </div>

          {modelTab === "llm" && (
            <>
              <div className="configured-model-strip" aria-label={tr("Configured Models", "已配置模型")}>
                {modelNames.length ? (
                  modelNames.map((modelName) => (
                    <button
                      key={modelName}
                      type="button"
                      className={modelName === selectedModelName ? "model-pill-button active" : "model-pill-button"}
                      onClick={() => setSelectedModelName(modelName)}
                    >
                      <span>{modelName}</span>
                      {defaultModel === modelName && <small>{tr("Default", "默认")}</small>}
                    </button>
                  ))
                ) : (
                  <span className="configured-model-empty">{tr("No configured models", "暂无已配置模型")}</span>
                )}
              </div>
              <div className="settings-form-grid">
                <label>
                  {tr("Vendor", "厂商")}
                  <select
                    value={vendor}
                    onChange={(e) =>
                      applyProviderPreset(e.target.value, "llm", {
                        setProvider: setVendor,
                        setModel: setNewModelName,
                        setUrl: setBaseUrl,
                      })
                    }
                  >
                    {providerOptionsFor(LLM_PROVIDER_OPTIONS).map((provider) => (
                      <option key={provider.value} value={provider.value}>
                        {provider.label}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  {tr("Model Name", "模型名称")}
                  <input value={newModelName} placeholder="deepseek-chat" onChange={(e) => updateNewModelName(e.target.value)} />
                </label>
                <label className="wide-field">
                  {tr("Base URL", "服务地址")}
                  <input value={baseUrl} onChange={(e) => setBaseUrl(e.target.value)} />
                </label>
                <label className="wide-field">
                  {tr("API Key", "API 密钥")}
                  {secretInput(apiKey, setApiKey, ["llms", selectedModelName, "api_key"])}
                </label>
                <label className="checkbox-line">
                  <input type="checkbox" checked={supportsResponseFormat} onChange={(e) => setSupportsResponseFormat(e.target.checked)} />
                  {tr("Supports Response Format", "支持 Response Format")}
                </label>
                <label className="checkbox-line">
                  <input
                    type="checkbox"
                    checked={retryWithoutResponseFormatOnTimeout}
                    onChange={(e) => setRetryWithoutResponseFormatOnTimeout(e.target.checked)}
                  />
                  {tr("Retry Without Response Format On Timeout", "超时时不带 Response Format 重试")}
                </label>
              </div>
              {generationForm("llms", selectedModelName)}
              <div className="toolbar-row settings-save-row">
                <button className="btn-danger" onClick={() => void removeModel()} disabled={!selectedModelName}>
                  {tr("Delete", "删除")}
                </button>
              </div>
            </>
          )}

          {modelTab === "live" && (
            <>
              <div className="configured-model-strip" aria-label={tr("Configured Live Models", "已配置 Live 模型")}>
                {liveModelNames.length ? (
                  liveModelNames.map((modelName) => (
                    <button
                      key={modelName}
                      type="button"
                      className={modelName === selectedLiveModelName ? "model-pill-button active" : "model-pill-button"}
                      onClick={() => setSelectedLiveModelName(modelName)}
                    >
                      <span>{modelName}</span>
                      {defaultLiveModel === modelName && <small>{tr("Default", "默认")}</small>}
                    </button>
                  ))
                ) : (
                  <span className="configured-model-empty">{tr("No configured live models", "暂无已配置 Live 模型")}</span>
                )}
              </div>
              <div className="settings-form-grid">
                <label>
                  {tr("Vendor", "厂商")}
                  <select
                    value={liveVendor}
                    onChange={(e) =>
                      applyProviderPreset(e.target.value, "llm", {
                        setProvider: setLiveVendor,
                        setModel: setNewLiveModelName,
                        setUrl: setLiveBaseUrl,
                      })
                    }
                  >
                    {providerOptionsFor(LLM_PROVIDER_OPTIONS).map((provider) => (
                      <option key={provider.value} value={provider.value}>
                        {provider.label}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  {tr("Model Name", "模型名称")}
                  <input value={newLiveModelName} placeholder="deepseek-chat" onChange={(e) => updateNewLiveModelName(e.target.value)} />
                </label>
                <label className="wide-field">
                  {tr("Base URL", "服务地址")}
                  <input value={liveBaseUrl} onChange={(e) => setLiveBaseUrl(e.target.value)} />
                </label>
                <label className="wide-field">
                  {tr("API Key", "API 密钥")}
                  {secretInput(liveApiKey, setLiveApiKey, ["live_models", selectedLiveModelName, "api_key"])}
                </label>
                <label className="checkbox-line">
                  <input type="checkbox" checked={liveSupportsResponseFormat} onChange={(e) => setLiveSupportsResponseFormat(e.target.checked)} />
                  {tr("Supports Response Format", "支持 Response Format")}
                </label>
                <label className="checkbox-line">
                  <input
                    type="checkbox"
                    checked={liveRetryWithoutResponseFormatOnTimeout}
                    onChange={(e) => setLiveRetryWithoutResponseFormatOnTimeout(e.target.checked)}
                  />
                  {tr("Retry Without Response Format On Timeout", "超时时不带 Response Format 重试")}
                </label>
              </div>
              {generationForm("live_models", selectedLiveModelName)}
              <div className="toolbar-row settings-save-row">
                <button className="btn-danger" onClick={() => void removeLiveModel()} disabled={!selectedLiveModelName}>
                  {tr("Delete", "删除")}
                </button>
              </div>
            </>
          )}

          {modelTab === "asr" && (
            <>
              <div className="settings-form-grid">
                <label>
                  {tr("Type", "类型")}
                  <input value={asrType} onChange={(e) => setAsrType(e.target.value)} />
                </label>
                <label>
                  {tr("Model", "模型")}
                  <input value={asrModel} onChange={(e) => setAsrModel(e.target.value)} />
                </label>
                <label className="wide-field">
                  {tr("Base URL", "服务地址")}
                  <input value={asrBaseUrl} onChange={(e) => setAsrBaseUrl(e.target.value)} />
                </label>
                <label className="wide-field">
                  {tr("API Key", "API 密钥")}
                  {secretInput(asrApiKey, setAsrApiKey, ["asr", "api_key"])}
                </label>
                <label>
                  {tr("Audio Format", "音频格式")}
                  <input value={asrAudioFormat} onChange={(e) => setAsrAudioFormat(e.target.value)} />
                </label>
                <label>
                  {tr("Sample Rate", "采样率")}
                  <input type="number" min={1} value={asrSampleRate} onChange={(e) => setAsrSampleRate(Number(e.target.value || 16000))} />
                </label>
              </div>
            </>
          )}

          {modelTab === "tts" && (
            <>
              <div className="settings-form-grid">
                <label>
                  {tr("Type", "类型")}
                  <input value={ttsType} onChange={(e) => setTtsType(e.target.value)} />
                </label>
                <label>
                  {tr("Model", "模型")}
                  <input value={ttsModel} onChange={(e) => setTtsModel(e.target.value)} />
                </label>
                <label className="wide-field">
                  {tr("Base URL", "服务地址")}
                  <input value={ttsBaseUrl} onChange={(e) => setTtsBaseUrl(e.target.value)} />
                </label>
                <label className="wide-field">
                  {tr("API Key", "API 密钥")}
                  {secretInput(ttsApiKey, setTtsApiKey, ["tts", "api_key"])}
                </label>
                <label>
                  {tr("Voice", "音色")}
                  <input value={ttsVoice} onChange={(e) => setTtsVoice(e.target.value)} />
                </label>
                <label>
                  {tr("Output format", "输出格式")}
                  <input value={ttsFormat} onChange={(e) => setTtsFormat(e.target.value)} />
                </label>
                <label>
                  {tr("Sample Rate", "采样率")}
                  <input type="number" min={1} value={ttsSampleRate} onChange={(e) => setTtsSampleRate(Number(e.target.value || 16000))} />
                </label>
                <label>
                  {tr("Channels", "通道")}
                  <input type="number" min={1} value={ttsChannels} onChange={(e) => setTtsChannels(Number(e.target.value || 1))} />
                </label>
                <label>
                  {tr("Volume", "音量")}
                  <input type="number" min={0} max={100} value={ttsVolume} onChange={(e) => setTtsVolume(Number(e.target.value || 70))} />
                </label>
                <label>
                  {tr("Speech Rate", "语速")}
                  <input type="number" step="0.1" value={ttsSpeechRate} onChange={(e) => setTtsSpeechRate(Number(e.target.value || 1))} />
                </label>
                <label>
                  {tr("Pitch Rate", "音调")}
                  <input type="number" step="0.1" value={ttsPitchRate} onChange={(e) => setTtsPitchRate(Number(e.target.value || 0))} />
                </label>
              </div>
              {extraFields(["tts"], audioFields)}
            </>
          )}

          {modelTab === "embedding" && (
              <div className="settings-subsection">
                <h4>{tr("Text Embedding", "文本 Embedding")}</h4>
                <div className="settings-form-grid">
                  <label>
                    {tr("Provider", "厂商")}
                    <select
                      value={embeddingProvider}
                      onChange={(e) =>
                        applyProviderPreset(e.target.value, "embedding", {
                          setProvider: setEmbeddingProvider,
                          setModel: setEmbeddingModelName,
                          setUrl: setEmbeddingBaseUrl,
                        })
                      }
                    >
                      {providerOptionsFor(TEXT_EMBEDDING_PROVIDER_OPTIONS).map((provider) => (
                        <option key={provider.value} value={provider.value}>
                          {provider.label}
                        </option>
                      ))}
                    </select>
                  </label>
                  <label>
                    {tr("Model", "模型")}
                    <input value={embeddingModelName} onChange={(e) => setEmbeddingModelName(e.target.value)} />
                  </label>
                  <label className="wide-field">
                    {tr("Base URL", "服务地址")}
                    <input value={embeddingBaseUrl} onChange={(e) => setEmbeddingBaseUrl(e.target.value)} />
                  </label>
                  <label className="wide-field">
                    {tr("API Key", "API 密钥")}
                    {secretInput(embeddingApiKey, setEmbeddingApiKey, ["embedding", "params", "api_key"])}
                  </label>
                  <label>
                    {tr("Timeout", "超时时间")}
                    <input type="number" min={1} value={embeddingTimeout} onChange={(e) => setEmbeddingTimeout(Number(e.target.value || 60))} />
                  </label>
                  <label>
                    {tr("Batch Size", "批量大小")}
                    <input type="number" min={1} value={embeddingBatchSize} onChange={(e) => setEmbeddingBatchSize(Number(e.target.value || 10))} />
                  </label>
                  <label>
                    {tr("Dimensions", "向量维度")}
                    <input type="number" min={0} value={embeddingDimensions} onChange={(e) => setEmbeddingDimensions(Number(e.target.value || 0))} />
                  </label>
                </div>
                {extraFields(["embedding"], providerExtraFields)}
              </div>
          )}

          {modelTab === "rerank" && (
              <div className="settings-subsection">
                <h4>{tr("Rerank", "Rerank 重排")}</h4>
                <div className="settings-form-grid">
                  <label>
                    {tr("Provider", "厂商")}
                    <select
                      value={rerankProvider}
                      onChange={(e) =>
                        applyProviderPreset(e.target.value, "rerank", {
                          setProvider: setRerankProvider,
                          setModel: setRerankModelName,
                          setUrl: setRerankBaseUrl,
                        })
                      }
                    >
                      {providerOptionsFor(RERANK_PROVIDER_OPTIONS).map((provider) => (
                        <option key={provider.value} value={provider.value}>
                          {provider.label}
                        </option>
                      ))}
                    </select>
                  </label>
                  <label>
                    {tr("Model", "模型")}
                    <input value={rerankModelName} onChange={(e) => setRerankModelName(e.target.value)} />
                  </label>
                  <label className="wide-field">
                    {tr("Base URL", "服务地址")}
                    <input value={rerankBaseUrl} onChange={(e) => setRerankBaseUrl(e.target.value)} />
                  </label>
                  <label className="wide-field">
                    {tr("API Key", "API 密钥")}
                    {secretInput(rerankApiKey, setRerankApiKey, ["rerank", "params", "api_key"])}
                  </label>
                  <label>
                    {tr("Timeout", "超时时间")}
                    <input type="number" min={1} value={rerankTimeout} onChange={(e) => setRerankTimeout(Number(e.target.value || 60))} />
                  </label>
                </div>
                {extraFields(["rerank"], providerExtraFields)}
              </div>
          )}

          {modelTab === "imageEmbedding" && (
              <div className="settings-subsection">
                <h4>{tr("Image Embedding", "图片 Embedding")}</h4>
                <div className="settings-form-grid">
                  <label>
                    {tr("Provider", "厂商")}
                    <select
                      value={imageEmbeddingProvider}
                      onChange={(e) =>
                        applyProviderPreset(e.target.value, "imageEmbedding", {
                          setProvider: setImageEmbeddingProvider,
                          setModel: setImageEmbeddingModelName,
                          setUrl: setImageEmbeddingBaseUrl,
                          setApiFormat: setImageEmbeddingApiFormat,
                        })
                      }
                    >
                      {providerOptionsFor(IMAGE_EMBEDDING_PROVIDER_OPTIONS).map((provider) => (
                        <option key={provider.value} value={provider.value}>
                          {provider.label}
                        </option>
                      ))}
                    </select>
                  </label>
                  <label>
                    {tr("Model", "模型")}
                    <input value={imageEmbeddingModelName} onChange={(e) => setImageEmbeddingModelName(e.target.value)} />
                  </label>
                  <label className="wide-field">
                    {tr("Service URL or Endpoint", "服务地址或接口地址")}
                    <input value={imageEmbeddingBaseUrl} onChange={(e) => setImageEmbeddingBaseUrl(e.target.value)} />
                  </label>
                  <label className="wide-field">
                    {tr("API Key", "API 密钥")}
                    {secretInput(imageEmbeddingApiKey, setImageEmbeddingApiKey, ["image", "params", "api_key"])}
                  </label>
                  <label>
                    {tr("API Format", "接口格式")}
                    <input value={imageEmbeddingApiFormat} placeholder="dashscope_multimodal" onChange={(e) => setImageEmbeddingApiFormat(e.target.value)} />
                  </label>
                  <label>
                    {tr("Embedding Dim", "索引维度")}
                    <input type="number" min={1} value={imageEmbeddingDim} onChange={(e) => setImageEmbeddingDim(Number(e.target.value || 2048))} />
                  </label>
                  <label>
                    {tr("Request Dimension", "请求维度")}
                    <input type="number" min={0} value={imageEmbeddingDimension} onChange={(e) => setImageEmbeddingDimension(Number(e.target.value || 0))} />
                  </label>
                  <label>
                    {tr("Timeout", "超时时间")}
                    <input type="number" min={1} value={imageEmbeddingTimeout} onChange={(e) => setImageEmbeddingTimeout(Number(e.target.value || 60))} />
                  </label>
                </div>
                {extraFields(["image"], providerExtraFields)}
              </div>
          )}

          {modelTab === "imageCaption" && (
              <div className="settings-subsection">
                <h4>{tr("Image Caption", "图片 Caption")}</h4>
                <label className="checkbox-line">
                  <input type="checkbox" checked={imageCaptionEnabled} onChange={(e) => setImageCaptionEnabled(e.target.checked)} />
                  {tr("Enable image caption", "启用图片 Caption")}
                </label>
                <div className="settings-form-grid">
                  <label>
                    {tr("Caption Source", "Caption 来源")}
                    <select value={imageCaptionSource} onChange={(e) => setImageCaptionSource(e.target.value)}>
                      <option value="auto">{tr("Auto", "自动")}</option>
                      <option value="parser_json">{tr("Parser JSON", "解析器 JSON")}</option>
                      <option value="model">{tr("Vision Model", "视觉模型")}</option>
                    </select>
                  </label>
                  <p className="hint wide-field">
                    {imageCaptionSource === "parser_json"
                      ? tr("Image files use the document parser first, then caption from parser JSON.", "图片文件会先走文档解析器，再从解析器 JSON 生成 Caption。")
                      : imageCaptionSource === "model"
                        ? tr("Image files skip the document parser and caption directly with the vision model.", "图片文件会跳过文档解析器，直接使用视觉模型生成 Caption。")
                        : tr("Image files use parser JSON first, then fall back to the vision model.", "图片文件会优先使用解析器 JSON，失败后回退到视觉模型。")}
                  </p>
                  {imageCaptionSource !== "model" && (
                    <label>
                      {tr("Parser JSON Max Chars", "解析器 JSON 最大字符数")}
                      <input type="number" min={100} value={imageCaptionParserJsonMaxChars} onChange={(e) => setImageCaptionParserJsonMaxChars(Number(e.target.value || 1200))} />
                    </label>
                  )}
                  {imageCaptionSource !== "parser_json" && (
                    <>
                      <label>
                        {tr("Provider", "厂商")}
                        <select
                          value={imageCaptionProvider}
                          onChange={(e) =>
                            applyProviderPreset(e.target.value, "caption", {
                              setProvider: setImageCaptionProvider,
                              setModel: setImageCaptionModelName,
                              setUrl: setImageCaptionBaseUrl,
                            })
                          }
                        >
                          {providerOptionsFor(IMAGE_CAPTION_PROVIDER_OPTIONS).map((provider) => (
                            <option key={provider.value} value={provider.value}>
                              {provider.label}
                            </option>
                          ))}
                        </select>
                      </label>
                      <label>
                        {tr("Model", "模型")}
                        <input value={imageCaptionModelName} onChange={(e) => setImageCaptionModelName(e.target.value)} />
                      </label>
                      <label className="wide-field">
                        {tr("Service URL or Endpoint", "服务地址或接口地址")}
                        <input value={imageCaptionBaseUrl} onChange={(e) => setImageCaptionBaseUrl(e.target.value)} />
                      </label>
                      <label className="wide-field">
                        {tr("API Key", "API 密钥")}
                        {secretInput(imageCaptionApiKey, setImageCaptionApiKey, ["document", "image_caption", "params", "api_key"])}
                      </label>
                      <label>
                        {tr("Timeout", "超时时间")}
                        <input
                          type="number"
                          min={1}
                          value={imageCaptionTimeout}
                          onChange={(e) => setImageCaptionTimeout(e.target.value === "" ? "" : Number(e.target.value))}
                        />
                      </label>
                      <label>
                        {tr("Temperature", "温度")}
                        <input
                          type="number"
                          min={0}
                          max={2}
                          step={0.1}
                          value={imageCaptionTemperature}
                          onChange={(e) => setImageCaptionTemperature(Number(e.target.value || 0))}
                        />
                      </label>
                      <label>
                        {tr("Max Tokens", "最大 Token 数")}
                        <input
                          type="number"
                          min={1}
                          value={imageCaptionMaxTokens}
                          onChange={(e) => setImageCaptionMaxTokens(Number(e.target.value || 512))}
                        />
                      </label>
                      <label className="checkbox-line">
                        <input
                          type="checkbox"
                          checked={imageCaptionDisableThinking}
                          onChange={(e) => setImageCaptionDisableThinking(e.target.checked)}
                        />
                        {tr("Disable thinking mode", "关闭思考模式")}
                      </label>
                      <label className="wide-field">
                        {tr("Prompt", "提示词")}
                        <textarea value={imageCaptionPrompt} rows={4} onChange={(e) => setImageCaptionPrompt(e.target.value)} />
                      </label>
                    </>
                  )}
                </div>
              </div>
          )}
        </section>
      )}

      {activeTab === "channel" && (
        <section className="card settings-panel">
          <div className="settings-card-header">
            <h3>{tr("Channels", "通道")}</h3>
            <div className="settings-header-actions">
              <button type="button" onClick={() => void refresh()}>{tr("Reload", "重载")}</button>
              <button type="button" className="btn-primary" onClick={() => void saveChannels()}>
                {tr("Save Channels", "保存通道")}
              </button>
            </div>
          </div>
          <div className="skill-tabs channel-tabs">
            <button className={channelTab === "email" ? "active" : ""} onClick={() => setChannelTab("email")}>
              {tr("Email", "邮箱")}
            </button>
            <button className={channelTab === "wechat" ? "active" : ""} onClick={() => setChannelTab("wechat")}>
              {tr("WeChat", "微信")}
            </button>
          </div>

          {channelTab === "email" && (
            <div className="channel-pane">
              <label className="checkbox-line">
                <input type="checkbox" checked={emailEnabled} onChange={(e) => setEmailEnabled(e.target.checked)} />
                {tr("Enable email channel", "启用邮箱通道")}
              </label>
              <div className="settings-form-grid">
                <label>
                  {tr("SMTP Host", "SMTP 服务器")}
                  <input value={emailHost} placeholder="smtp.example.com" onChange={(e) => setEmailHost(e.target.value)} />
                </label>
                <label>
                  {tr("SMTP Port", "SMTP 端口")}
                  <input type="number" min={1} max={65535} value={emailPort} onChange={(e) => setEmailPort(Number(e.target.value || 465))} />
                </label>
                <label>
                  {tr("Username", "用户名")}
                  <input value={emailUsername} onChange={(e) => setEmailUsername(e.target.value)} />
                </label>
                <label>
                  {tr("Password", "密码")}
                  {secretInput(emailPassword, setEmailPassword, ["channels", "email", "password"])}
                </label>
                <label>
                  {tr("From Address", "发件地址")}
                  <input value={emailFrom} onChange={(e) => setEmailFrom(e.target.value)} />
                </label>
                <label>
                  {tr("To Address", "收件地址")}
                  <input value={emailTo} onChange={(e) => setEmailTo(e.target.value)} />
                </label>
                <label className="checkbox-line wide-field">
                  <input type="checkbox" checked={emailUseTls} onChange={(e) => setEmailUseTls(e.target.checked)} />
                  TLS
                </label>
              </div>
            </div>
          )}

          {channelTab === "wechat" && (
            <div className="channel-pane">
              <label className="checkbox-line">
                <input type="checkbox" checked={wechatEnabled} onChange={(e) => setWechatEnabled(e.target.checked)} />
                {tr("Enable WeChat channel", "启用微信通道")}
              </label>
              <div className="settings-form-grid">
                <label>
                  {tr("Plugin", "插件")}
                  <input value={wechatPluginName} onChange={(e) => setWechatPluginName(e.target.value)} />
                </label>
                <label>
                  {tr("Session ID", "会话 ID")}
              {secretInput(wechatSessionId, setWechatSessionId, ["channels", "wechat", "session_id"])}
                </label>
                <label className="wide-field">
                  {tr("Bind URL", "绑定地址")}
                  <input value={wechatBindUrl} onChange={(e) => setWechatBindUrl(e.target.value)} />
                </label>
                <label className="wide-field">
                  {tr("Base URL", "服务地址")}
                  <input value={wechatBaseUrl} onChange={(e) => setWechatBaseUrl(e.target.value)} />
                </label>
                <label className="wide-field">
                  {tr("Bot Token", "机器人 Token")}
                  {secretInput(wechatBotToken, setWechatBotToken, ["channels", "wechat", "bot_token"])}
                </label>
                <label>
                  {tr("Bot ID", "机器人 ID")}
                  <input value={wechatBotId} onChange={(e) => setWechatBotId(e.target.value)} />
                </label>
              </div>
            </div>
          )}

        </section>
      )}

      {activeTab === "knowledge" && (
        <section className="card settings-panel">
          <div className="settings-card-header">
            <h3>{tr("Knowledge Base", "知识库")}</h3>
            <div className="settings-header-actions">
              <button type="button" onClick={() => void refresh()}>{tr("Reload", "重载")}</button>
              <button type="button" className="btn-primary" onClick={() => void saveKnowledgeBase()}>
                {tr("Save Knowledge Base", "保存知识库")}
              </button>
            </div>
          </div>
          <div className="settings-form-grid">
            <label className="wide-field">
              {tr("Server URL", "服务地址")}
              <input value={kbServerUrl} onChange={(e) => setKbServerUrl(e.target.value)} />
            </label>
            <label>
              {tr("Database Type", "数据库类型")}
              <select value={kbDbType} onChange={(e) => setKbDbType(e.target.value)}>
                <option value="file">{tr("File", "文件")}</option>
                <option value="faiss">FAISS</option>
                <option value="chroma">Chroma</option>
                <option value="elastic_search">Elasticsearch</option>
              </select>
            </label>
            {(kbDbType === "faiss" || kbDbType === "chroma") && (
              <label className="wide-field">
                {tr("Persist Directory", "持久化目录")}
                <input value={kbDbPersistDirectory} onChange={(e) => setKbDbPersistDirectory(e.target.value)} />
              </label>
            )}
            {kbDbType === "chroma" && (
              <label className="wide-field">
                {tr("Chroma URL", "Chroma 地址")}
                <input value={kbDbUrl} placeholder="http://127.0.0.1:8000" onChange={(e) => setKbDbUrl(e.target.value)} />
              </label>
            )}
            {kbDbType === "elastic_search" && (
              <>
                <label className="wide-field">
                  {tr("Elasticsearch URL", "Elasticsearch 地址")}
                  <input value={kbDbUrl} placeholder="http://127.0.0.1:9200" onChange={(e) => setKbDbUrl(e.target.value)} />
                </label>
                <label className="wide-field">
                  {tr("API Key", "API 密钥")}
                  {secretInput(kbDbKey, setKbDbKey, ["knowledge_base", "db", "key"])}
                </label>
                <label>
                  {tr("Username", "用户名")}
                  <input value={kbDbUsername} onChange={(e) => setKbDbUsername(e.target.value)} />
                </label>
                <label>
                  {tr("Password", "密码")}
                  {secretInput(kbDbPassword, setKbDbPassword, ["knowledge_base", "db", "password"])}
                </label>
              </>
            )}
            <label>
              {tr("Retrieval Type", "检索类型")}
              <select value={kbRetrievalType} onChange={(e) => setKbRetrievalType(e.target.value)}>
                <option value="rt_hybrid">{tr("Hybrid", "混合检索")}</option>
                <option value="rt_vector">{tr("Vector", "向量检索")}</option>
                <option value="rt_keyword">{tr("Keyword", "关键词检索")}</option>
              </select>
            </label>
            <label>
              {tr("Top K", "返回数量")}
              <input type="number" min={1} value={kbTopK} onChange={(e) => setKbTopK(Number(e.target.value || 3))} />
            </label>
            <label>
              {tr("Threshold", "阈值")}
              <input type="number" step="0.01" value={kbThreshold} onChange={(e) => setKbThreshold(Number(e.target.value || 0))} />
            </label>
          </div>
          {extraFields(["knowledge_base"], kbConnectionFields)}
        </section>
      )}

      {activeTab === "document" && (
        <section className="card settings-panel">
          <div className="settings-card-header">
            <h3>{tr("Document Parsing", "文档解析")}</h3>
            <div className="settings-header-actions">
              <button type="button" onClick={() => void refresh()}>{tr("Reload", "重载")}</button>
              <button type="button" className="btn-primary" onClick={() => void saveDocumentParsing()}>
                {tr("Save Document Parsing", "保存文档解析")}
              </button>
            </div>
          </div>
          <div className="settings-form-grid">
            <label>
              {tr("Parser", "解析器")}
              <select value={docParserType} onChange={(e) => setDocParserType(asDocumentParserType(e.target.value))}>
                <option value="mineru">MinerU</option>
                <option value="paddleocr">PaddleOCR</option>
              </select>
            </label>
            {docParserType === "mineru" && (
              <>
            <label>
              {tr("MinerU Backend", "MinerU 后端")}
              <select value={docParserBackend} onChange={(e) => setDocParserBackend(asMinerUBackend(e.target.value))}>
                <option value="pipeline">pipeline</option>
                <option value="vlm-http-client">vlm-http-client</option>
              </select>
            </label>
            {docParserBackend === "vlm-http-client" && (
              <label>
                {tr("MinerU Server URL", "MinerU 服务地址")}
                <input value={docMineruServerUrl} onChange={(e) => setDocMineruServerUrl(e.target.value)} />
              </label>
            )}
              </>
            )}
            {docParserType === "paddleocr" && (
              <>
                <label>
                  {tr("PaddleOCR Mode", "PaddleOCR 模式")}
                  <select value={docPaddleOcrMode} onChange={(e) => setDocPaddleOcrMode(asPaddleOcrMode(e.target.value))}>
                    <option value="server">{tr("VLM Server", "VLM 服务")}</option>
                    <option value="local">{tr("Local", "本地推理")}</option>
                  </select>
                </label>
                {docPaddleOcrMode === "server" && (
                  <>
                    <label>
                      {tr("PaddleOCR VL Backend", "PaddleOCR VL 后端")}
                      <select value={docPaddleOcrBackend} onChange={(e) => setDocPaddleOcrBackend(e.target.value)}>
                        {PADDLEOCR_SERVER_BACKENDS.map((backend) => (
                          <option key={backend} value={backend}>
                            {backend}
                          </option>
                        ))}
                      </select>
                    </label>
                    <label>
                      {tr("PaddleOCR VL Server URL", "PaddleOCR VL 后端地址")}
                      <input value={docPaddleOcrServerUrl} onChange={(e) => setDocPaddleOcrServerUrl(e.target.value)} />
                    </label>
                    <label>
                      {tr("VLM API Model Name", "VLM API 模型名称")}
                      <input value={docPaddleOcrApiModelName} onChange={(e) => setDocPaddleOcrApiModelName(e.target.value)} />
                    </label>
                    <label>
                      {tr("PaddleOCR API Key", "PaddleOCR API Key")}
                      {secretInput(docPaddleOcrApiKey, setDocPaddleOcrApiKey, ["document", "parser", "paddleocr", "vl_rec_api_key"])}
                    </label>
                    <label>
                      {tr("PaddleOCR Max Concurrency", "PaddleOCR Max Concurrency")}
                      <input type="number" min={1} value={docPaddleOcrMaxConcurrency} onChange={(e) => setDocPaddleOcrMaxConcurrency(e.target.value)} />
                    </label>
                  </>
                )}
                {docPaddleOcrMode === "local" && (
                  <>
                    <label>
                      {tr("PaddleOCR Model Name", "PaddleOCR 本地模型名称")}
                      <input value={docPaddleOcrLocalModelName} onChange={(e) => setDocPaddleOcrLocalModelName(e.target.value)} />
                    </label>
                    <label>
                      {tr("PaddleOCR Device", "PaddleOCR 设备")}
                      <input placeholder="cpu, gpu, npu, xpu, dcu" value={docPaddleOcrDevice} onChange={(e) => setDocPaddleOcrDevice(e.target.value)} />
                    </label>
                    <label>
                      {tr("Pipeline Version", "产线版本")}
                      <select value={docPaddleOcrPipelineVersion} onChange={(e) => setDocPaddleOcrPipelineVersion(e.target.value)}>
                        <option value="">{tr("Default", "默认")}</option>
                        <option value="v1">v1</option>
                        <option value="v1.5">v1.5</option>
                      </select>
                    </label>
                    <label>
                      {tr("PaddleOCR VL Model Dir", "PaddleOCR VL 模型目录")}
                      <input value={docPaddleOcrModelDir} onChange={(e) => setDocPaddleOcrModelDir(e.target.value)} />
                    </label>
                    <label>
                      {tr("Layout Model Dir", "版面检测模型目录")}
                      <input value={docPaddleOcrLayoutModelDir} onChange={(e) => setDocPaddleOcrLayoutModelDir(e.target.value)} />
                    </label>
                    <label className="checkbox-row">
                      <input
                        type="checkbox"
                        checked={docPaddleOcrRequireLocalModels}
                        onChange={(e) => setDocPaddleOcrRequireLocalModels(e.target.checked)}
                      />
                      {tr("Require Local Models", "仅使用本地模型")}
                    </label>
                    <label>
                      {tr("Idle Timeout Seconds", "无输出超时秒数")}
                      <input
                        type="number"
                        min={30}
                        value={docPaddleOcrIdleTimeout}
                        onChange={(e) => setDocPaddleOcrIdleTimeout(Number(e.target.value || 300))}
                      />
                    </label>
                  </>
                )}
                <label>
                  {tr("PaddleOCR Extra Args", "PaddleOCR 额外参数")}
                  <input value={docPaddleOcrExtraArgs} onChange={(e) => setDocPaddleOcrExtraArgs(e.target.value)} />
                </label>
                <div className="paddleocr-option-grid">
                  <label className="checkbox-line">
                    <input
                      type="checkbox"
                      checked={docPaddleOcrUseLayoutDetection}
                      onChange={(e) => setDocPaddleOcrUseLayoutDetection(e.target.checked)}
                    />
                    {tr("Use Layout Detection", "启用版面检测")}
                  </label>
                  <label className="checkbox-line">
                    <input
                      type="checkbox"
                      checked={docPaddleOcrUseDocOrientationClassify}
                      onChange={(e) => setDocPaddleOcrUseDocOrientationClassify(e.target.checked)}
                    />
                    {tr("Use Doc Orientation Classify", "启用文档方向分类")}
                  </label>
                  <label className="checkbox-line">
                    <input
                      type="checkbox"
                      checked={docPaddleOcrUseDocUnwarping}
                      onChange={(e) => setDocPaddleOcrUseDocUnwarping(e.target.checked)}
                    />
                    {tr("Use Doc Unwarping", "启用文档矫正")}
                  </label>
                  <label className="checkbox-line">
                    <input
                      type="checkbox"
                      checked={docPaddleOcrUseChartRecognition}
                      onChange={(e) => setDocPaddleOcrUseChartRecognition(e.target.checked)}
                    />
                    {tr("Use Chart Recognition", "启用图表识别")}
                  </label>
                  <label className="checkbox-line">
                    <input
                      type="checkbox"
                      checked={docPaddleOcrUseSealRecognition}
                      onChange={(e) => setDocPaddleOcrUseSealRecognition(e.target.checked)}
                    />
                    {tr("Use Seal Recognition", "启用印章识别")}
                  </label>
                  <label className="checkbox-line">
                    <input
                      type="checkbox"
                      checked={docPaddleOcrUseOcrForImageBlock}
                      onChange={(e) => setDocPaddleOcrUseOcrForImageBlock(e.target.checked)}
                    />
                    {tr("Use OCR For Image Block", "图片块使用 OCR")}
                  </label>
                </div>
              </>
            )}
            <label>
              {tr("Document Store Mode", "文档存储模式")}
              <input value={docStoreMode} onChange={(e) => setDocStoreMode(e.target.value)} />
            </label>
            <label>
              {tr("Chunk Mode", "分块模式")}
              <select value={docChunkMode} onChange={(e) => setDocChunkMode(asDocumentChunkMode(e.target.value))}>
                {DOCUMENT_CHUNK_MODES.map((mode) => (
                  <option key={mode} value={mode}>
                    {mode}
                  </option>
                ))}
              </select>
            </label>
            <label>
              {tr("Engine File Size", "引擎文件大小")}
              <input type="number" min={1} value={docEngineFileSize} onChange={(e) => setDocEngineFileSize(Number(e.target.value || 1073741824))} />
            </label>
            <label>
              {tr("Engine Page Size", "引擎页数")}
              <input type="number" min={1} value={docEnginePageSize} onChange={(e) => setDocEnginePageSize(Number(e.target.value || 9999))} />
            </label>
            <label>
              {tr("Max Page Size", "最大页数")}
              <input type="number" min={1} value={docMaxPageSize} onChange={(e) => setDocMaxPageSize(Number(e.target.value || 100))} />
            </label>
            <label>
              {tr("Marker Engine BS", "Marker 引擎批量大小")}
              <input type="number" min={1} value={docMarkerEngineBs} onChange={(e) => setDocMarkerEngineBs(Number(e.target.value || 4))} />
            </label>
            <label>
              {tr("Picture Width", "图片宽度")}
              <input type="number" min={1} value={docPicWidth} onChange={(e) => setDocPicWidth(Number(e.target.value || 336))} />
            </label>
          </div>
          {extraFields(["document", "parser"], documentParserFields)}
          {extraFields(["document"], documentFields)}
          {docParserType === "paddleocr" && extraFields(["document", "parser", "paddleocr"], ocrFields)}
          <div className="settings-subsection settings-divider">
            <div className="settings-section-header">
              <h4>{tr("Office preview", "Office 文件预览")}</h4>
              <div className="settings-header-actions">
                <button type="button" className="btn-primary" onClick={() => void saveExtras("office_preview", officeFields,
                  tr("Office preview settings saved", "Office 预览设置已保存"))}>{tr("Save", "保存")}</button>
              </div>
            </div>
            {extraFields(["office_preview"], officeFields)}
          </div>
        </section>
      )}

      {activeTab === "theme" && (
        <section className="card settings-panel">
          <div className="settings-card-header">
            <h3>{tr("Theme", "主题")}</h3>
            <div className="settings-header-actions">
              <button type="button" className="btn-primary" onClick={() => void saveTheme()}>{tr("Save Theme", "保存主题")}</button>
            </div>
          </div>
          <div className="settings-form-grid">
            <div className="wide-field theme-preset-panel">
              <span>{tr("Theme Modes", "主题模式")}</span>
              <div className="theme-preset-grid">
                {THEME_PRESETS.flatMap((preset) =>
                  (["light", "dark"] as const).map((mode) => {
                    const palette = preset[mode];
                    return (
                      <button
                        key={`${preset.key}-${mode}`}
                        type="button"
                        className={`theme-preset-button ${themePreset === preset.key && themeMode === mode ? "active" : ""}`}
                        onClick={() => {
                          setThemePreset(preset.key);
                          setThemeMode(mode);
                          setAccentColor(preset.accent);
                        }}
                        title={`${tr(preset.labelEn, preset.labelZh)} · ${mode === "light" ? tr("Light", "浅色") : tr("Dark", "深色")}`}
                      >
                        <span className="theme-preset-preview" aria-hidden="true">
                          <span style={{ background: palette.bgPrimary }} />
                          <span style={{ background: palette.bgTertiary }} />
                          <span style={{ background: preset.accent }} />
                        </span>
                        <span>
                          {tr(preset.labelEn, preset.labelZh)}
                          <small>{mode === "light" ? tr("Light", "浅色") : tr("Dark", "深色")}</small>
                        </span>
                      </button>
                    );
                  }),
                )}
              </div>
            </div>
          </div>
        </section>
      )}

    </div>
  );
}

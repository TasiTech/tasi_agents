export type SettingField = {
  key: string;
  en: string;
  zh: string;
  kind?: "number" | "boolean" | "object" | "secret";
  fallback?: string | number | boolean;
  min?: number;
  max?: number;
  integer?: boolean;
};

export const generationFields: SettingField[] = [
  { key: "temperature", en: "Temperature", zh: "温度（Temperature）", kind: "number", min: 0, max: 2 },
  { key: "top_p", en: "Top P", zh: "采样范围（Top P）", kind: "number", min: 0, max: 1 },
  { key: "max_completion_tokens", en: "Maximum output tokens", zh: "最大输出 Token 数", kind: "number", min: 1, max: 2147483647, integer: true },
  { key: "frequency_penalty", en: "Frequency penalty", zh: "频率惩罚", kind: "number", min: -2, max: 2 },
  { key: "presence_penalty", en: "Presence penalty", zh: "存在惩罚", kind: "number", min: -2, max: 2 },
];

export const audioFields: SettingField[] = [
  { key: "mode", en: "Submission mode", zh: "发送模式", fallback: "commit" },
  { key: "aformat", en: "Provider audio format", zh: "服务端音频格式", fallback: "pcm" },
  { key: "cantonese_model", en: "Cantonese model", zh: "粤语模型" },
  { key: "cantonese_voice", en: "Cantonese voice", zh: "粤语音色" },
];

export const providerExtraFields: SettingField[] = [
  { key: "extra_params", en: "Additional provider parameters (JSON)", zh: "附加模型参数（JSON）", kind: "object" },
];

export const officeFields: SettingField[] = [
  { key: "viewer_url", en: "ONLYOFFICE viewer URL", zh: "ONLYOFFICE 查看器地址" },
  { key: "storage_url", en: "Document source URL", zh: "文档服务回调地址" },
  { key: "jwt_secret", en: "JWT signing secret", zh: "JWT 签名密钥", kind: "secret" },
];

export const kbConnectionFields: SettingField[] = [
  { key: "internal_api_port", en: "Local service port", zh: "内部服务端口", kind: "number", fallback: 10706, min: 1, max: 65535 },
  { key: "access_token", en: "Remote knowledge-base token", zh: "远程知识库令牌", kind: "secret" },
];

export const bootstrapAdminFields: SettingField[] = [
  { key: "DEFAULT_ADMIN_USERNAME", en: "Initial administrator username", zh: "初始管理员用户名" },
  { key: "DEFAULT_ADMIN_PASSWORD", en: "Initial administrator password", zh: "初始管理员密码", kind: "secret" },
  { key: "DEFAULT_ADMIN_PHONE", en: "Initial administrator phone", zh: "初始管理员手机号", kind: "secret" },
];

export const documentFields: SettingField[] = [
  { key: "index_images", en: "Index document images", zh: "索引文档图片", kind: "boolean", fallback: true },
];

export const documentParserFields: SettingField[] = [
  { key: "image_mode", en: "Image extraction mode", zh: "图片解析模式", fallback: "parser" },
];

export const ocrFields: SettingField[] = [
  { key: "cache_home", en: "Model cache directory", zh: "模型缓存目录" },
];

export function parseSettingsField(field: SettingField, value: string | boolean): unknown {
  if (typeof value === "boolean") return value;
  const text = value.trim();
  switch (field.kind) {
    case "number": {
      if (!text) return undefined;
      const number = Number(text);
      if (!Number.isFinite(number) || (field.integer && !Number.isInteger(number)) ||
          (field.min !== undefined && number < field.min) ||
          (field.max !== undefined && number > field.max)) throw new Error(field.key);
      return number;
    }
    case "object": {
      if (!text) return undefined;
      const entry: unknown = JSON.parse(text);
      if (!entry || typeof entry !== "object" || Array.isArray(entry)) throw new Error(field.key);
      return entry;
    }
    case "secret": return value === "" ? undefined : value;
    default: return text;
  }
}

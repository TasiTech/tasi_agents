import { lazy, Suspense, useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { ReactNode } from "react";
import {
  Alert,
  Avatar,
  Button,
  Checkbox,
  ConfigProvider,
  Form,
  Input,
  Layout,
  Menu,
  Space,
  Tabs,
  Tag,
  Typography,
  theme as antdTheme,
} from "antd";
import type { InputRef, MenuProps } from "antd";
import {
  ApiOutlined,
  AuditOutlined,
  ArrowRightOutlined,
  BranchesOutlined,
  ClockCircleOutlined,
  DatabaseOutlined,
  FileTextOutlined,
  FolderOutlined,
  GlobalOutlined,
  TeamOutlined,
  HistoryOutlined,
  LockOutlined,
  LogoutOutlined,
  MenuFoldOutlined,
  MenuUnfoldOutlined,
  MessageOutlined,
  RobotOutlined,
  SettingOutlined,
  ToolOutlined,
  UserOutlined,
} from "@ant-design/icons";
import { ApiClient, type ConversationProject } from "./api/client";
import { applyThemeConfig, getThemePalette } from "./theme";
import type { AuthUser, HistoryRecord, UiLanguage, UserRole } from "./types";
import { loadRememberedUsername, readSavedPassword, requestPasswordSave, storeRememberedUsername } from "./utils/rememberLogin";

const AgentsPage = lazy(() => import("./pages/AgentsPage"));
const ChatPage = lazy(() => import("./pages/ChatPage"));
const DocumentsPage = lazy(() => import("./pages/DocumentsPage"));
const DocsPage = lazy(() => import("./pages/DocsPage"));
const HistoryPage = lazy(() => import("./pages/HistoryPage"));
const ProjectsPage = lazy(() => import("./pages/ProjectsPage"));
const KnowledgeBasePage = lazy(() => import("./pages/KnowledgeBasePage"));
const SettingsPage = lazy(() => import("./pages/SettingsPage"));
const TasksPage = lazy(() => import("./pages/TasksPage"));
const WorkflowsPage = lazy(() => import("./pages/WorkflowsPage"));
const SandboxPage = lazy(() => import("./pages/SandboxPage"));
const AuditPage = lazy(() => import("./pages/AuditPage"));
const TeamsPage = lazy(() => import("./pages/TeamsPage"));

type PageKey = "Chat" | "Projects" | "History" | "Tasks" | "Knowledge Base" | "Agents" | "Workflows" | "MCPs" | "Skills" | "Docs" | "Settings" | "Sandbox" | "Audit" | "Teams";
type KnowledgeTab = "documents" | "knowledge";

interface ConnectionState {
  host: string;
  port: number;
  userId: string;
}

interface BrandConfig {
  name: string;
  shortName: string;
  logoText: string;
  logoUrl: string;
  taglineZh: string;
  taglineEn: string;
}

declare global {
  interface Window {
    tasiBrandRequest?: Promise<Record<string, unknown> | null>;
  }
}

const LOCAL_KEY = "tasi_webui_connection";
const AUTH_KEY = "tasi_webui_auth";
const LANGUAGE_KEY = "tasi_webui_language";
const BRAND_KEY = "tasi_webui_brand";
const PAGE_KEY = "tasi_webui_page";
const { Content, Sider } = Layout;
const { Text, Title } = Typography;

const DEFAULT_BRAND: BrandConfig = {
  name: "TASI Agents",
  shortName: "TASI",
  logoText: "TA",
  logoUrl: "",
  taglineZh: "智能体空间",
  taglineEn: "WORKSPACE",
};

function normalizeBrandConfig(value: unknown): BrandConfig {
  const record = value && typeof value === "object" && !Array.isArray(value) ? (value as Record<string, unknown>) : {};
  const name = typeof record.name === "string" && record.name.trim() ? record.name.trim() : DEFAULT_BRAND.name;
  const shortName = typeof record.short_name === "string" && record.short_name.trim() ? record.short_name.trim() : name;
  const rawLogoText = typeof record.logo_text === "string" ? record.logo_text.trim() : "";
  const fallbackLogoText = shortName
    .split(/\s+/)
    .map((part) => part[0])
    .join("")
    .slice(0, 3)
    .toUpperCase();
  return {
    name,
    shortName,
    logoText: (rawLogoText || fallbackLogoText || DEFAULT_BRAND.logoText).slice(0, 4),
    logoUrl: typeof record.logo_url === "string" ? record.logo_url.trim() : "",
    taglineZh:
      typeof record.tagline_zh === "string" && record.tagline_zh.trim()
        ? record.tagline_zh.trim()
        : typeof record.tagline === "string" && record.tagline.trim()
          ? record.tagline.trim()
          : DEFAULT_BRAND.taglineZh,
    taglineEn:
      typeof record.tagline_en === "string" && record.tagline_en.trim()
        ? record.tagline_en.trim()
        : typeof record.tagline === "string" && record.tagline.trim()
          ? record.tagline.trim()
          : DEFAULT_BRAND.taglineEn,
  };
}

function brandTagline(brand: BrandConfig, language: UiLanguage): string {
  return language === "zh" ? brand.taglineZh : brand.taglineEn;
}

function loadBrand(): BrandConfig {
  try {
    return normalizeBrandConfig(JSON.parse(localStorage.getItem(BRAND_KEY) || "null"));
  } catch {
    return DEFAULT_BRAND;
  }
}

function saveBrand(brand: BrandConfig): void {
  try {
    localStorage.setItem(BRAND_KEY, JSON.stringify({
      name: brand.name,
      short_name: brand.shortName,
      logo_text: brand.logoText,
      logo_url: brand.logoUrl,
      tagline_zh: brand.taglineZh,
      tagline_en: brand.taglineEn,
    }));
  } catch { /* A large logo or blocked storage should not prevent showing the brand. */ }
}

function BrandLogo({ brand, className = "" }: { brand: BrandConfig; className?: string }): JSX.Element {
  return (
    <div className={`logo-icon ${brand.logoUrl ? "has-image" : ""} ${className}`.trim()}>
      {brand.logoUrl ? <img src={brand.logoUrl} alt="" /> : brand.logoText}
    </div>
  );
}

function makeAntDesignTheme(themeConfig: Record<string, unknown> | null | undefined) {
  const palette = getThemePalette(themeConfig);
  const accent = palette.accent;
  return {
    algorithm: palette.dark ? antdTheme.darkAlgorithm : antdTheme.defaultAlgorithm,
    token: {
      colorPrimary: accent,
      colorInfo: accent,
      colorSuccess: "#52c41a",
      colorWarning: "#faad14",
      colorError: "#ff4d4f",
      colorBgLayout: palette.bgPrimary,
      colorBgContainer: palette.bgSecondary,
      colorBgElevated: palette.bgSecondary,
      colorFillTertiary: palette.bgTertiary,
      colorText: palette.textPrimary,
      colorTextSecondary: palette.textSecondary,
      colorTextTertiary: palette.textMuted,
      colorBorder: palette.border,
      colorBorderSecondary: palette.border,
      borderRadius: 8,
      fontFamily: `"IBM Plex Sans", "Segoe UI", "PingFang SC", "Microsoft YaHei", ui-sans-serif, system-ui, sans-serif`,
    },
    components: {
      Button: {
        controlHeight: 36,
        borderRadius: 8,
      },
      Card: {
        borderRadiusLG: 8,
        paddingLG: 20,
      },
      Layout: {
        siderBg: palette.sidebarBg,
        bodyBg: palette.bgPrimary,
        triggerBg: palette.sidebarBg,
      },
      Menu: {
        itemBorderRadius: 8,
        itemHeight: 42,
        itemMarginBlock: 4,
        itemSelectedBg: palette.dark ? `color-mix(in srgb, ${accent} 24%, transparent)` : palette.bgTertiary,
        itemSelectedColor: accent,
        itemColor: palette.textSecondary,
      },
      Modal: {
        borderRadiusLG: 12,
      },
    },
  };
}

const PAGE_META: Record<
  PageKey,
  { title: Record<UiLanguage, string>; subtitle: Record<UiLanguage, string>; api: string; accent: string }
> = {
  Chat: {
    title: { zh: "会话", en: "Chat" },
    subtitle: { zh: "", en: "" },
    api: "/chat/interact_chat",
    accent: "AI",
  },
  History: {
    title: { zh: "历史", en: "History" },
    subtitle: {
      zh: "按会话查看、刷新和清理历史记录。",
      en: "Browse, refresh, and clear history by session.",
    },
    api: "/history/*",
    accent: "HIS",
  },
  Tasks: {
    title: { zh: "定时任务", en: "Scheduled Tasks" },
    subtitle: {
      zh: "创建、启停和立即运行定时智能体任务。",
      en: "Create, pause, and run scheduled Agent tasks.",
    },
    api: "/tasks/*",
    accent: "TSK",
  },
  "Knowledge Base": {
    title: { zh: "知识库", en: "Knowledge Base" },
    subtitle: {
      zh: "管理文档、知识库绑定和文本/图片检索测试。",
      en: "Manage documents, KB bindings, and text/image retrieval tests.",
    },
    api: "/doc + /file + /kb",
    accent: "KB",
  },
  Agents: {
    title: { zh: "智能体", en: "Agents" },
    subtitle: { zh: "管理 Agents，配置工具链与子 Agent。", en: "Manage Agents, tool chains, and sub-agents." },
    api: "/agent/*",
    accent: "OPS",
  },
  Workflows: {
    title: { zh: "工作流", en: "Workflows" },
    subtitle: {
      zh: "拖拽、连接、编辑并保存低代码智能体工作流。",
      en: "Drag, connect, edit, and save low-code agent workflows.",
    },
    api: "/agent/update_agents",
    accent: "WF",
  },
  MCPs: {
    title: { zh: "数据接入", en: "MCPs" },
    subtitle: {
      zh: "管理 MCP Server 配置，并将外部工具服务接入 Agent 工具链。",
      en: "Manage MCP server configs and connect external tool services to Agents.",
    },
    api: "/agent/get_mcps",
    accent: "MCP",
  },
  Skills: {
    title: { zh: "技能", en: "Skills" },
    subtitle: {
      zh: "上传、查看和删除技能包，让 Agent 按任务加载专门能力。",
      en: "Upload, inspect, and delete skill packages for task-specific Agent capabilities.",
    },
    api: "/agent/get_skills",
    accent: "SKL",
  },
  Docs: {
    title: { zh: "文档", en: "Docs" },
    subtitle: {
      zh: "浏览 TASI Agents 的 API 接口说明，支持中英文切换。",
      en: "Browse TASI Agents API documentation in Chinese or English.",
    },
    api: "/docs/api.md",
    accent: "DOC",
  },
  Settings: {
    title: { zh: "设置", en: "Settings" },
    subtitle: { zh: "维护 WebUI 默认连接、模型、通道和主题配置。", en: "Maintain WebUI defaults, models, channels, and theme configuration." },
    api: "/settings/*",
    accent: "CFG",
  },
  Sandbox: {
    title: { zh: "沙箱", en: "Sandbox" },
    subtitle: { zh: "查看执行策略，管理任务与隔离环境。", en: "Review execution policies and manage tasks and isolated environments." },
    api: "/sandbox/*", accent: "BOX",
  },
  Audit: {
    title: { zh: "审计", en: "Audit" },
    subtitle: { zh: "查看用量统计、任务执行状态和审计记录。", en: "Review usage statistics, task status, and audit records." },
    api: "/chat/usage/rankings + /chat/task_monitor", accent: "AUD",
  },
  Teams: {
    title: { zh: "团队", en: "Teams" },
    subtitle: { zh: "管理团队成员，共享智能体和知识库。", en: "Manage members and share agents and knowledge bases." },
    api: "/teams", accent: "TEAM",
  },
  Projects: {
    title: { zh: "项目", en: "Projects" },
    subtitle: { zh: "按项目组织会话。", en: "Organize conversations by project." },
    api: "/history/projects", accent: "PRJ",
  },
};

const NAV_ITEMS: PageKey[] = ["Chat", "Projects", "History", "Tasks", "Knowledge Base", "Agents", "Workflows", "MCPs", "Skills", "Teams", "Sandbox", "Audit", "Docs", "Settings"];

function loadPage(user: AuthUser): PageKey {
  try {
    const saved = sessionStorage.getItem(`${PAGE_KEY}:${user.user_id}`);
    const page = NAV_ITEMS.find(item => item === saved);
    if (page && (page !== "Sandbox" || user.role === "admin")) return page;
  } catch {
    // Navigation still works when browser storage is unavailable.
  }
  return "Chat";
}

function savePage(userId: string, page?: PageKey): void {
  try {
    const key = `${PAGE_KEY}:${userId}`;
    if (page) sessionStorage.setItem(key, page);
    else sessionStorage.removeItem(key);
  } catch {
    // Page restoration is optional.
  }
}
const NAV_ICON: Record<PageKey, ReactNode> = {
  Chat: <MessageOutlined />,
  Projects: <FolderOutlined />,
  History: <HistoryOutlined />,
  Tasks: <ClockCircleOutlined />,
  "Knowledge Base": <DatabaseOutlined />,
  Agents: <RobotOutlined />,
  Workflows: <BranchesOutlined />,
  MCPs: <ApiOutlined />,
  Skills: <ToolOutlined />,
  Docs: <FileTextOutlined />,
  Settings: <SettingOutlined />,
  Sandbox: <LockOutlined />,
  Audit: <AuditOutlined />,
  Teams: <TeamOutlined />,
};

const NAV_ICON_CLASS: Record<PageKey, string> = {
  Chat: "chat",
  Projects: "history",
  History: "history",
  Tasks: "tasks",
  "Knowledge Base": "knowledge",
  Agents: "agents",
  Workflows: "workflows",
  MCPs: "mcps",
  Skills: "skills",
  Docs: "docs",
  Settings: "settings",
  Sandbox: "settings",
  Audit: "history",
  Teams: "agents",
};

function navIcon(item: PageKey): JSX.Element {
  return <span className={`nav-icon nav-icon-${NAV_ICON_CLASS[item]}`}>{NAV_ICON[item]}</span>;
}

function defaultApiHost(): string {
  return window.location.hostname || "127.0.0.1";
}

function loadConnection(): ConnectionState {
  try {
    const defaultHost = defaultApiHost();
    const raw = localStorage.getItem(LOCAL_KEY);
    if (!raw) {
      return { host: defaultHost, port: 10706, userId: "111111" };
    }
    const parsed = JSON.parse(raw) as Partial<ConnectionState>;
    return {
      host: String(parsed.host || defaultHost),
      port: Number(parsed.port || 10706),
      userId: String(parsed.userId || "111111"),
    };
  } catch {
    return { host: defaultApiHost(), port: 10706, userId: "111111" };
  }
}

function saveConnection(state: ConnectionState): void {
  localStorage.setItem(LOCAL_KEY, JSON.stringify(state));
}

function saveAuth(user: AuthUser | null): void {
  if (!user) {
    localStorage.removeItem(AUTH_KEY);
    return;
  }
  localStorage.setItem(AUTH_KEY, JSON.stringify(user));
}

function AuthPage({
  api,
  onAuthenticated,
  language,
  onLanguageChange,
  brand,
  tr,
}: {
  api: ApiClient;
  onAuthenticated: (user: AuthUser) => void;
  language: UiLanguage;
  onLanguageChange: (language: UiLanguage) => void;
  brand: BrandConfig;
  tr: (en: string, zh: string) => string;
}): JSX.Element {
  const [mode, setMode] = useState<"login" | "register">("login");
  const [username, setUsername] = useState(loadRememberedUsername);
  const [rememberLogin, setRememberLogin] = useState(Boolean(username));
  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");
  const usernameInput = useRef<InputRef>(null);
  const passwordInput = useRef<InputRef>(null);
  const passwordLookup = useRef<AbortController>();
  const restoredFor = useRef("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [activeHomeNav, setActiveHomeNav] = useState("agents");

  useEffect(() => {
    if (mode !== "login" || !rememberLogin) return;
    const remembered = loadRememberedUsername();
    if (!remembered) return;
    const lookup = new AbortController();
    passwordLookup.current = lookup;
    void readSavedPassword(remembered, lookup.signal).then(saved => {
      if (!saved || lookup.signal.aborted || loadRememberedUsername() !== remembered ||
          usernameInput.current?.input?.value.trim() !== remembered || passwordInput.current?.input?.value) return;
      restoredFor.current = remembered;
      setPassword(saved);
    });
    return () => passwordLookup.current?.abort();
  }, [mode, rememberLogin]);

  const switchMode = (nextMode: "login" | "register"): void => {
    if (mode === nextMode || busy) return;
    passwordLookup.current?.abort();
    restoredFor.current = "";
    setMode(nextMode);
    setError("");
    setPassword("");
    setUsername(nextMode === "login" && rememberLogin ? loadRememberedUsername() : "");
  };

  const openSignIn = (nextMode: "login" | "register"): void => {
    switchMode(nextMode);
    document.getElementById("signin")?.scrollIntoView({ block: "center", behavior: "smooth" });
    document.getElementById("auth-username")?.focus({ preventScroll: true });
  };

  const submit = async (): Promise<void> => {
    if (busy) return;
    passwordLookup.current?.abort();
    // Password managers can populate the inputs without firing React's change handler.
    const nextUsername = (usernameInput.current?.input?.value ?? username).trim();
    let nextPassword = passwordInput.current?.input?.value ?? password;
    const canRestore = mode === "login" && rememberLogin && nextUsername === loadRememberedUsername();
    if (restoredFor.current && nextUsername !== restoredFor.current && nextPassword === password) {
      nextPassword = "";
      restoredFor.current = "";
      setPassword("");
    }
    if (!nextUsername || (!nextPassword && !canRestore)) {
      setError(tr("Username and password are required.", "请输入用户名和密码。"));
      return;
    }
    setUsername(nextUsername);
    setPassword(nextPassword);
    setBusy(true);
    setError("");
    try {
      if (!nextPassword) {
        const lookup = new AbortController();
        passwordLookup.current = lookup;
        nextPassword = await readSavedPassword(nextUsername, lookup.signal, "optional");
        if (lookup.signal.aborted) return;
        // Native autofill can complete while the credential picker is active.
        nextPassword ||= passwordInput.current?.input?.value ?? "";
        if (!nextPassword || usernameInput.current?.input?.value.trim() !== nextUsername) {
          setError(tr("Username and password are required.", "请输入用户名和密码。"));
          return;
        }
        restoredFor.current = nextUsername;
        setPassword(nextPassword);
      }
      const result = mode === "login" ? await api.loginUser(nextUsername, nextPassword) : await api.registerUser(nextUsername, nextPassword, phone.trim());
      if (result.result_code !== 0) {
        throw new Error(result.result_message || tr("Authentication failed", "认证失败"));
      }
      const role: UserRole = result.role === "admin" ? "admin" : "user";
      const user = {
        user_id: result.user_id,
        username: result.username || nextUsername,
        role,
        phone: result.phone || "",
      };
      if (mode === "login" && rememberLogin) {
        storeRememberedUsername(nextUsername);
        void requestPasswordSave(nextUsername, nextPassword);
      }
      onAuthenticated(user);
    } catch (e) {
      const message = e instanceof Error ? e.message : "";
      if (e instanceof TypeError || /^HTTP 5\d\d\b/.test(message)) {
        setError(tr("The service is temporarily unavailable. Please try again shortly.", "登录服务暂不可用，请稍后重试。"));
      } else if (mode === "login" && /^HTTP 401\b/.test(message)) {
        if (restoredFor.current === nextUsername) {
          restoredFor.current = "";
          setPassword("");
        }
        setError(tr("Incorrect username or password.", "用户名或密码不正确。"));
      } else if (/^HTTP 429\b/.test(message)) {
        setError(tr("Too many attempts. Please try again shortly.", "尝试次数过多，请稍后重试。"));
      } else {
        setError(mode === "login" ? tr("Could not sign in. Please try again.", "登录失败，请重试。")
          : tr("Could not register. Check the information and try again.", "注册失败，请核对填写的信息后重试。"));
      }
    } finally {
      setBusy(false);
    }
  };

  const homeNavItems = [
    { key: "agents", label: tr("Agents", "智能体") },
    { key: "skills", label: tr("Skills", "技能") },
    { key: "workflows", label: tr("Workflows", "工作流") },
    { key: "knowledge", label: tr("Knowledge Base", "知识库") },
    { key: "mcps", label: tr("MCPs", "数据接入") },
  ];

  return (
    <div className="auth-page home-redesign" lang={language === "zh" ? "zh-CN" : "en"}>
      <header className="home-topbar">
        <div className="home-brand">
          <BrandLogo brand={brand} />
          <div>
            <strong>{brand.name}</strong>
          </div>
        </div>
        <nav className="home-nav" aria-label={tr("Home navigation", "首页导航")}>
          {homeNavItems.map((item) => (
            <a key={item.key} className={activeHomeNav === item.key ? "active" : ""} href={`#${item.key}`} onClick={() => setActiveHomeNav(item.key)} aria-current={activeHomeNav === item.key ? "location" : undefined}>
              {item.label}
            </a>
          ))}
        </nav>
        <Space className="home-actions" size={10}>
          <Button
            className="home-language-button"
            icon={<GlobalOutlined />}
            onClick={() => onLanguageChange(language === "zh" ? "en" : "zh")}
            title={tr("Switch language", "切换语言")}
            aria-label={tr("Switch language", "切换语言")}
          >
            {language === "zh" ? "中文" : "English"}
          </Button>
          <Button type="text" className="home-login-button" onClick={() => openSignIn("login")}>
            {tr("Login", "登录")}
          </Button>
          <Button type="primary" className="home-start-button" icon={<ArrowRightOutlined />} onClick={() => openSignIn("register")}>
            {tr("Get Started", "开始使用")}
          </Button>
        </Space>
      </header>

      <main className="home-main">
        <section className="home-hero" id="overview">
          <div className="home-hero-inner">
          <div className="home-copy">
            <div className="home-kicker"><span className="home-kicker-line" />{tr("CONNECTED INTELLIGENCE", "连接企业知识与行动")}</div>
            <h1>
              {tr("Enterprise", "企业级")}<br />
              <span>{tr("Agent Space", "智能体空间")}</span>
            </h1>
            <p className="home-hero-subtitle">{tr("Bring intelligence into everyday work.", "让智能融入每一天的工作。")}</p>
            <div className="home-enterprise-strip">
              <span><RobotOutlined />{tr("Agents", "智能体协作")}</span>
              <span><BranchesOutlined />{tr("Workflows", "流程编排")}</span>
              <span><DatabaseOutlined />{tr("Knowledge", "企业知识")}</span>
            </div>
          </div>
          <section className="home-auth-panel" id="signin" aria-label={tr("Authentication", "登录注册")}>
            <div className="auth-panel-head">
              <div>
                <span className="auth-panel-eyebrow">{tr("YOUR WORKSPACE", "你的企业工作空间")}</span>
                <Title level={3}>{mode === "login" ? tr("Welcome back", "欢迎回来") : tr("Create account", "创建账号")}</Title>
                <Text type="secondary">
                  {mode === "login"
                    ? tr("Your team, knowledge, and agents. Together.", "与团队、知识和智能体，在这里汇合。")
                    : tr("Start your next chapter of intelligent work.", "开启你与智能体协作的新篇章。")}
                </Text>
              </div>
            </div>
            <Tabs
              className="auth-tabs-v3"
              activeKey={mode}
              onChange={(key) => switchMode(key as "login" | "register")}
              items={[
                { key: "login", label: tr("Login", "登录") },
                { key: "register", label: tr("Register", "注册") },
              ]}
            />
            <Form className="auth-form-v2" layout="vertical" method="post" name={`tasi-${mode}`} onFinish={() => void submit()}>
              <Form.Item label={tr("Username", "用户名")} htmlFor="auth-username" required>
                <Input ref={usernameInput} id="auth-username" name={mode === "login" ? "username" : "register_username"} prefix={<UserOutlined />} placeholder={tr("Enter your username", "请输入用户名")} size="large" value={username} autoComplete="username" onChange={(event) => {
                  passwordLookup.current?.abort();
                  const next = event.target.value;
                  if (restoredFor.current && next.trim() !== restoredFor.current) {
                    restoredFor.current = "";
                    setPassword("");
                  }
                  setUsername(next);
                }} />
              </Form.Item>
              {mode === "register" && (
                <Form.Item label={tr("Phone", "手机号")} htmlFor="auth-phone">
                  <Input id="auth-phone" placeholder={tr("Enter your phone number", "请输入手机号")} size="large" value={phone} autoComplete="tel" onChange={(e) => setPhone(e.target.value)} />
                </Form.Item>
              )}
              <Form.Item label={tr("Password", "密码")} htmlFor="auth-password" required>
                <Input.Password
                  ref={passwordInput}
                  id="auth-password"
                  name={mode === "login" ? "password" : "new_password"}
                  prefix={<LockOutlined />}
                  placeholder={tr("Enter your password", "请输入密码")}
                  size="large"
                  value={password}
                  autoComplete={mode === "login" ? "current-password" : "new-password"}
                  onChange={(event) => {
                    passwordLookup.current?.abort();
                    restoredFor.current = "";
                    setPassword(event.target.value);
                  }}
                />
              </Form.Item>
              {mode === "login" && (
                <div className="auth-remember-row">
                  <Checkbox
                    checked={rememberLogin}
                    disabled={busy}
                    onChange={(event) => {
                      setUsername(usernameInput.current?.input?.value ?? username);
                      setPassword(passwordInput.current?.input?.value ?? password);
                      setRememberLogin(event.target.checked);
                      if (!event.target.checked) {
                        passwordLookup.current?.abort();
                        storeRememberedUsername("");
                      }
                    }}
                  >
                    {tr("Remember username and password", "记住用户名和密码")}
                  </Checkbox>
                </div>
              )}
              <Button className="auth-submit-button" type="primary" size="large" htmlType="submit" loading={busy} block>
                {mode === "login" ? tr("Enter workspace", "进入工作空间") : tr("Create account", "创建账号")}<ArrowRightOutlined />
              </Button>
            </Form>
            <div className="auth-switch-row">
              <span>{mode === "login" ? tr("No account yet?", "还没有账号？") : tr("Already registered?", "已经有账号？")}</span>
              <Button type="link" onClick={() => switchMode(mode === "login" ? "register" : "login")}>
                {mode === "login" ? tr("Create one", "立即注册") : tr("Sign in", "去登录")}
              </Button>
            </div>
            {error && <Alert className="auth-error" type="error" showIcon message={error} />}
          </section>
          </div>
        </section>
        <section className="home-capabilities" aria-label={tr("Workspace", "工作空间")}>
          <div className="home-section-head">
            <h2>{tr("One space. Connected work.", "一个空间，连接所有工作")}</h2>
            <span>{tr("From knowledge to action", "从知识到行动")}</span>
          </div>
          <div className="home-capability-grid">
            {[
              { id: "agents", icon: <RobotOutlined />, title: tr("Agents", "智能体"), copy: tr("Your digital teammates", "你的数字同事") },
              { id: "skills", icon: <ToolOutlined />, title: tr("Skills", "技能"), copy: tr("Expertise, ready to use", "让专业能力随时就绪") },
              { id: "workflows", icon: <BranchesOutlined />, title: tr("Workflows", "工作流"), copy: tr("Turn ideas into action", "让想法成为行动") },
              { id: "knowledge", icon: <DatabaseOutlined />, title: tr("Knowledge Base", "知识库"), copy: tr("Knowledge that connects", "让企业知识流动起来") },
              { id: "mcps", icon: <ApiOutlined />, title: tr("Integrations", "数据接入"), copy: tr("Connected to your business", "连接你的业务系统") },
            ].map((item) => (
              <button type="button" className={`home-capability-card capability-${item.id}`} id={item.id} key={item.id} onClick={() => { setActiveHomeNav(item.id); openSignIn("login"); }}>
                <span className="home-capability-icon">{item.icon}</span>
                <span className="home-capability-label"><strong>{item.title}</strong><span>{item.copy}</span></span>
                <ArrowRightOutlined className="home-capability-arrow" />
              </button>
            ))}
          </div>
        </section>
      </main>
      <footer className="home-footer"><span>{brand.name}</span><span>{tr("Enterprise Agent Space", "企业级智能体空间")}</span></footer>
    </div>
  );
}

export default function App(): JSX.Element {
  const [selectedPage, setPage] = useState<PageKey>("Chat");
  const [language, setLanguage] = useState<UiLanguage>(() => (localStorage.getItem(LANGUAGE_KEY) === "en" ? "en" : "zh"));
  const [sidebarCollapsed, setSidebarCollapsed] = useState(() => localStorage.getItem("tasi_webui_sidebar_collapsed") === "1");
  const [narrowViewport, setNarrowViewport] = useState(false);
  const [connection, setConnection] = useState<ConnectionState>(() => loadConnection());
  const [auth, setAuth] = useState<AuthUser | null>(null);
  const page = selectedPage === "Sandbox" && auth?.role !== "admin" ? "Chat" : selectedPage;
  const [chatOpened, setChatOpened] = useState(false);
  const [sessionReady, setSessionReady] = useState(false);
  const [themeConfig, setThemeConfig] = useState<Record<string, unknown> | null>(null);
  const [brandConfig, setBrandConfig] = useState<BrandConfig>(() => loadBrand());
  const [brandReady, setBrandReady] = useState(false);
  const [openedChatSession, setOpenedChatSession] = useState<{ id: string; nonce: number; records?: HistoryRecord[]; fresh?: boolean } | null>(null);
  const [projectDirectory, setProjectDirectory] = useState<{ userId: string; items: ConversationProject[]; error?: string }>();
  const [projectRevision, setProjectRevision] = useState(0);
  const [openedChatAgent, setOpenedChatAgent] = useState<{ name: string; nonce: number } | null>(null);
  const [knowledgeSelectedKb, setKnowledgeSelectedKb] = useState("");
  const [knowledgeTab, setKnowledgeTab] = useState<KnowledgeTab>("documents");
  const [savedTip, setSavedTip] = useState("");

  const languageRef = useRef(language);
  languageRef.current = language;
  const api = useMemo(() => new ApiClient("/api", (en, zh) => languageRef.current === "zh" ? zh : en), []);
  const antdConfig = useMemo(() => makeAntDesignTheme(themeConfig), [themeConfig]);
  const currentPage = PAGE_META[page];
  const effectiveSidebarCollapsed = sidebarCollapsed || narrowViewport;
  const tr = useCallback((en: string, zh: string): string => language === "zh" ? zh : en, [language]);
  const pageLoading = <div className="tool-empty" role="status">{tr("Loading…", "加载中…")}</div>;
  const projectOwner = auth?.user_id;
  const needsProjects = page === "Chat" || page === "Projects" || page === "History";
  const directory = projectDirectory?.userId === projectOwner ? projectDirectory : undefined;
  const projects = directory?.items ?? [];

  useEffect(() => {
    if (auth && page === "Skills") {
      // Start reading the catalog while React downloads the skills page.
      void api.getSkills(connection.userId).catch(() => undefined);
    }
  }, [api, auth, page, connection.userId]);

  useEffect(() => {
    if (!projectOwner) {
      setProjectDirectory(undefined);
      return;
    }
    if (!needsProjects) return;
    let active = true;
    void api.listProjects().then(({ projects: items }) => {
      if (active) setProjectDirectory({ userId: projectOwner, items: items || [] });
    }).catch((err: unknown) => {
      if (active) setProjectDirectory({ userId: projectOwner, items: [], error: String(err) });
    });
    return () => { active = false; };
  }, [api, projectOwner, needsProjects, projectRevision]);

  useEffect(() => {
    let cancelled = false;
    const clearAuth = (): void => { saveAuth(null); setAuth(null); setChatOpened(false); };
    window.addEventListener("tasi:unauthorized", clearAuth);
    void api.getSession().then(({ user }) => {
      if (!cancelled) {
        setPage(loadPage(user));
        setAuth(user);
        setConnection((current) => ({ ...current, userId: user.user_id }));
      }
    }).catch(() => { if (!cancelled) clearAuth(); }).finally(() => { if (!cancelled) setSessionReady(true); });
    return () => { cancelled = true; window.removeEventListener("tasi:unauthorized", clearAuth); };
  }, [api]);

  useEffect(() => {
    let active = true;
    void (window.tasiBrandRequest ?? Promise.resolve(null)).then(brand => {
      if (!active) return;
      if (brand) {
        const next = normalizeBrandConfig(brand);
        saveBrand(next);
        setBrandConfig(next);
      }
      setBrandReady(true);
    });
    return () => { active = false; };
  }, []);

  const changeLanguage = (next: UiLanguage): void => {
    localStorage.setItem(LANGUAGE_KEY, next);
    setLanguage(next);
  };

  useEffect(() => {
    if (!auth) {
      applyThemeConfig(null);
      setThemeConfig(null);
      return;
    }
    let cancelled = false;
    void api
      .getSettings(connection.userId)
      .then((result) => {
        if (!cancelled) {
          const nextTheme = (result.settings?.theme ?? null) as Record<string, unknown> | null;
          setThemeConfig(nextTheme);
          applyThemeConfig(nextTheme);
        }
      })
      .catch(() => {
        if (!cancelled) {
          setThemeConfig(null);
          applyThemeConfig(null);
        }
      });
    return () => {
      cancelled = true;
    };
  }, [api, auth, connection.userId]);

  useEffect(() => {
    if (auth && auth.role !== "admin" && connection.userId !== auth.user_id) {
      setConnection((current) => ({ ...current, userId: auth.user_id }));
    }
  }, [auth, connection.userId]);

  useEffect(() => {
    if (brandReady && document.title !== brandConfig.name) document.title = brandConfig.name;
  }, [brandConfig.name, brandReady]);

  useEffect(() => {
    if (auth && page === "Chat") setChatOpened(true);
  }, [auth, page]);

  const handleAuthenticated = (user: AuthUser): void => {
    const nextConnection = { ...connection, userId: user.user_id };
    saveAuth(user);
    saveConnection(nextConnection);
    setAuth(user);
    setConnection(nextConnection);
    setPage(loadPage(user));
  };

  const logout = async (): Promise<void> => {
    try {
      await api.logoutUser();
    } catch (error) {
      setSavedTip(tr("Logout failed; please retry.", "退出失败，请重试。"));
      return;
    }
    saveAuth(null);
    if (auth) savePage(auth.user_id);
    setAuth(null);
    setChatOpened(false);
    setOpenedChatSession(null);
    setOpenedChatAgent(null);
    setPage("Chat");
  };

  const updateAuthUser = useCallback((user: AuthUser): void => {
    saveAuth(user);
    setAuth(user);
  }, []);

  const updateBrand = useCallback((brand: Record<string, unknown>): void => {
    const nextBrand = normalizeBrandConfig(brand);
    saveBrand(nextBrand);
    setBrandConfig(nextBrand);
  }, []);

  const saveDefaults = (): void => {
    saveConnection(connection);
    setSavedTip(tr("Default connection saved", "默认连接已保存"));
    setTimeout(() => setSavedTip(""), 2000);
  };

  const navigate = (next: PageKey): void => {
    if (auth) savePage(auth.user_id, next);
    setPage(next);
  };

  const openHistorySession = (sessionId: string, records: HistoryRecord[] = [], fresh = false): void => {
    setOpenedChatSession({ id: sessionId, records, fresh, nonce: Date.now() });
    navigate("Chat");
  };

  const openAgentChat = (agentName: string): void => {
    setOpenedChatAgent({ name: agentName, nonce: Date.now() });
    navigate("Chat");
  };

  const menuItems = useMemo<MenuProps["items"]>(
    () =>
      NAV_ITEMS.filter((item) => item !== "Sandbox" || auth?.role === "admin").map((item) => ({
        key: item,
        icon: navIcon(item),
        label: PAGE_META[item].title[language],
        title: PAGE_META[item].title[language],
      })),
    [language, auth?.role],
  );

  if (!sessionReady || !brandReady) {
    return <div role="status">{tr("Loading…", "加载中…")}</div>;
  }

  if (!auth) {
    return (
      <ConfigProvider theme={antdConfig}>
        <AuthPage
          api={api}
          onAuthenticated={handleAuthenticated}
          language={language}
          onLanguageChange={changeLanguage}
          brand={brandConfig}
          tr={tr}
        />
      </ConfigProvider>
    );
  }

  return (
    <ConfigProvider theme={antdConfig}>
      <Layout className={`app-shell workspace-redesign ${effectiveSidebarCollapsed ? "sidebar-collapsed" : ""}`}>
      <Sider className="sidebar" width={240} collapsedWidth={64} collapsed={effectiveSidebarCollapsed} breakpoint="lg" onBreakpoint={setNarrowViewport} trigger={null}>
        <div className="sidebar-logo">
          <BrandLogo brand={brandConfig} />
          <div className="logo-copy">
            <div className="logo-head">
              <div className="logo-text">{brandConfig.name}</div>
              <Button
                className="lang-toggle"
                size="small"
                icon={<GlobalOutlined />}
                onClick={() =>
                  setLanguage((current) => {
                    const next = current === "zh" ? "en" : "zh";
                    localStorage.setItem(LANGUAGE_KEY, next);
                    return next;
                  })
                }
                title={tr("Switch language", "切换语言")}
                aria-label={tr("Switch language", "切换语言")}
              >
                {language === "zh" ? "EN" : "中"}
              </Button>
            </div>
            <div className="logo-sub">{brandTagline(brandConfig, language)}</div>
          </div>
        </div>
        <div className="nav-section">
          <div className="nav-toolbar">
            <Button
              type="text"
              className="sidebar-collapse-button"
              icon={effectiveSidebarCollapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
              disabled={narrowViewport}
              onClick={() =>
                setSidebarCollapsed((value) => {
                  localStorage.setItem("tasi_webui_sidebar_collapsed", value ? "0" : "1");
                  return !value;
                })
              }
              title={sidebarCollapsed ? tr("Expand sidebar", "展开工作区侧栏") : tr("Collapse sidebar", "收起工作区侧栏")}
              aria-label={sidebarCollapsed ? tr("Expand sidebar", "展开工作区侧栏") : tr("Collapse sidebar", "收起工作区侧栏")}
            />
          </div>
          <div className="nav-label">{tr("Workspace", "工作区")}</div>
          <Menu
            className="workspace-menu"
            mode="inline"
            selectedKeys={[page]}
            items={menuItems}
            onClick={({ key }) => navigate(key as PageKey)}
          />
        </div>
        <div className="workspace-sidebar-footer">
          <span className="workspace-footer-mark"><BranchesOutlined /></span>
          <div><strong>{brandConfig.shortName}</strong><span>{tr("Enterprise Agent Space", "企业级智能体空间")}</span></div>
        </div>
      </Sider>

      <Content className="main-pane">
        <section className={`page ${page === "Chat" ? "page-chat" : ""}`}>
          <div className="page-header">
            <div className="workspace-breadcrumb">
              <strong>{currentPage.title[language]}</strong>
            </div>
            <div className="page-header-actions">
              {false && page !== "Chat" && (
                <div className="top-user-id" title={tr("User ID", "用户 ID")}>
                  <span>{tr("User ID", "用户 ID")}</span>
                  <strong>{connection.userId}</strong>
                </div>
              )}
              <div className="top-user-id user-summary" title={auth.username}>
                <Avatar size={32} icon={<UserOutlined />} />
                <div>
                  <Tag>{auth.role === "admin" ? tr("Admin", "管理员") : tr("User", "普通用户")}</Tag>
                  <strong>{auth.username}</strong>
                </div>
              </div>
              <Button className="compact-button" icon={<LogoutOutlined />} onClick={logout}>
                {tr("Logout", "退出")}
              </Button>
              {savedTip && <p className="ok-text compact-notice">{savedTip}</p>}
            </div>
          </div>

          {page !== "Chat" && (
            <header className="workspace-page-intro">
              <span className="workspace-page-icon" aria-hidden="true">{NAV_ICON[page]}</span>
              <div><h1>{currentPage.title[language]}</h1><p>{page === "Audit" && auth.role !== "admin"
                ? tr("Review your usage and activity trends.", "查看个人用量和使用趋势。")
                : currentPage.subtitle[language]}</p></div>
            </header>
          )}
          {(page === "Chat" || chatOpened) && <div className="workspace-chat-slot" hidden={page !== "Chat"}>
            <Suspense fallback={pageLoading}>
              <ChatPage
                key={connection.userId}
                api={api}
                userId={connection.userId}
                active={page === "Chat"}
                openedSession={openedChatSession}
                projects={projects}
                openAgent={openedChatAgent}
                tr={tr}
              />
            </Suspense>
          </div>}
          <Suspense fallback={pageLoading}>
          {page === "Projects" && <ProjectsPage api={api} userId={connection.userId} projects={projects}
            loading={!directory} projectError={directory?.error || ""} onProjectsChange={() => setProjectRevision((value) => value + 1)}
            onOpenSession={openHistorySession} tr={tr} />}
          {page === "History" && <HistoryPage api={api} userId={connection.userId} projects={projects} onOpenSession={openHistorySession} tr={tr} />}
          {page === "Tasks" && <TasksPage api={api} userId={connection.userId} tr={tr} />}
          {page === "Sandbox" && auth?.role === "admin" && <SandboxPage key={connection.userId} api={api} userId={connection.userId} tr={tr} />}
          {page === "Audit" && <AuditPage key={auth.user_id} api={api} admin={auth.role === "admin"} tr={tr} />}
          {page === "Teams" && auth && <TeamsPage key={auth.user_id} api={api} userId={auth.user_id} tr={tr} />}
          {page === "Knowledge Base" && (
            <div className="knowledge-tab-page">
              <div className="skill-tabs knowledge-subtabs" role="tablist" aria-label={tr("Knowledge base sections", "知识库分区")}>
                <button className={knowledgeTab === "documents" ? "active" : ""} onClick={() => setKnowledgeTab("documents")} role="tab" aria-selected={knowledgeTab === "documents"}>
                  {tr("Document Management", "文档管理")}
                </button>
                <button className={knowledgeTab === "knowledge" ? "active" : ""} onClick={() => setKnowledgeTab("knowledge")} role="tab" aria-selected={knowledgeTab === "knowledge"}>
                  {tr("Knowledge Base Management", "知识库管理")}
                </button>
              </div>
              {knowledgeTab === "documents" && (
                <DocumentsPage
                  api={api}
                  userId={connection.userId}
                  tr={tr}
                />
              )}
              {knowledgeTab === "knowledge" && (
                <KnowledgeBasePage
                  api={api}
                  userId={connection.userId}
                  selectedKb={knowledgeSelectedKb}
                  onSelectedKbChange={setKnowledgeSelectedKb}
                  tr={tr}
                />
              )}
            </div>
          )}
          {page === "Agents" && <AgentsPage key={connection.userId} api={api} userId={connection.userId} tr={tr} onOpenAgent={openAgentChat} />}
          {page === "Workflows" && <WorkflowsPage api={api} userId={connection.userId} tr={tr} />}
          {page === "MCPs" && <AgentsPage key={connection.userId} api={api} userId={connection.userId} fixedTab="mcps" tr={tr} />}
          {page === "Skills" && <AgentsPage key={connection.userId} api={api} userId={connection.userId} fixedTab="skills" tr={tr} />}
          {page === "Docs" && <DocsPage language={language} tr={tr} />}
          {page === "Settings" && (
            <SettingsPage
              api={api}
              userId={connection.userId}
              host={connection.host}
              port={connection.port}
              onConnectionChange={setConnection}
              onSaveDefaults={saveDefaults}
              role={auth.role}
              authUser={auth}
              onAuthChange={updateAuthUser}
              onThemeChange={setThemeConfig}
              onBrandChange={updateBrand}
              tr={tr}
            />
          )}
          </Suspense>
        </section>
      </Content>
      </Layout>
    </ConfigProvider>
  );
}

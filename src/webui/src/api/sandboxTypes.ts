export interface SandboxSettings {
  mode: "disabled" | "docker" | "native" | "vm";
  image: string;
  network_enabled: boolean;
  memory_mb: number;
  cpu_limit: number;
  pids_limit: number;
  timeout_seconds: number;
  max_output_kb: number;
  idle_minutes: number;
  workspace_scope: "temporary" | "user" | "agent-user" | "conversation";
  max_concurrent_jobs: number;
  max_concurrent_per_user: number;
  max_pending_jobs: number;
  max_pending_per_user: number;
  queue_timeout_seconds: number;
  max_file_mb: number;
}

export interface VmSettingsUpdate {
  host: string;
  port: number;
  users: string[];
  revision: string;
}

export interface VmSettings extends VmSettingsUpdate {
  tls: { ca: boolean; cert: boolean; key: boolean };
  source: "deployment" | "admin";
}

export interface VmResources {
  vcpus: number;
  memory_mib: number;
  data_gib: number;
}

export interface DockerPolicy {
  user: "root" | "agent";
  network: boolean;
  private_network?: boolean;
  private_networks?: string[];
  ssh?: boolean;
  gpu_count: number;
}

export function privateNetworkEntries(text: string): string[] {
  return [...new Set(text.split(/[\s,，;；]+/).filter(Boolean))];
}

export function validPrivateNetwork(value: string): boolean {
  if (!/^(?:0|[1-9]\d{0,2})(?:\.(?:0|[1-9]\d{0,2})){3}(?:\/[1-9]\d?|:[1-9]\d{0,4}(?:-[1-9]\d{0,4})?)?$/.test(value)) return false;
  const [address, suffix] = value.split(/[/:]/);
  const hasPort = value.includes(":");
  if (hasPort) {
    const [first, last = first] = suffix.split("-").map(Number);
    if (first > last || last > 65535) return false;
  }
  const bytes = address.split(".").map(Number);
  if (bytes.some(n => n > 255)) return false;
  const [a, b] = bytes;
  const min = a === 10 ? 8 : a === 172 && b >= 16 && b <= 31 ? 12 : a === 192 && b === 168 ? 16 : 33;
  const prefix = Number(hasPort ? 32 : suffix ?? 32);
  return prefix >= min && prefix <= 32
    && bytes.reduce((ip, byte) => ip * 256 + byte, 0) % (2 ** (32 - prefix)) === 0;
}

export interface VmExecution {
  docker?: DockerPolicy | null;
  runtime: "docker" | "native";
  resources: VmResources | null;
  revision: string;
  /** Only the managed Docker deployment may select a runtime archive. */
  archive_id?: string | null;
}

export function executionPolicy(value: VmExecution, dockerBackend: boolean): VmExecution {
  const { runtime, resources, revision } = value;
  return dockerBackend
    ? { runtime, resources, revision, archive_id: value.archive_id ?? null,
        ...(value.docker && runtime === "docker" ? { docker: value.docker } : {}) }
    : { runtime, resources, revision };
}

export interface SandboxStatus {
  vm_required?: boolean;
  execution_backend?: "vm" | "docker";
  docker_runtime?: "kata" | "docker";
  execution_environment?: SandboxSettings["mode"];
  local_dev?: boolean;
  vm_configured?: boolean;
  vm_users_enabled?: boolean;
  vm_settings?: VmSettings;
  vm_execution?: VmExecution;
  settings: SandboxSettings;
  native: { available: boolean; backend: string; platform: string; message: string };
  docker: { available: boolean; message: string };
  scope: string;
  queue: Record<string, number>;
}

/** Read deployment policy before legacy sandbox settings or unsaved form fields. */
export function sandboxPolicy(status: SandboxStatus) {
  const mode = status.vm_required ? "vm" : status.execution_environment ?? status.settings.mode;
  const vm = status.vm_settings;
  const configured = status.vm_configured ?? (!vm || Boolean(vm.host && vm.tls.ca && vm.tls.cert && vm.tls.key));
  return {
    mode,
    localDev: mode !== "vm" && status.local_dev === true,
    hostExecution: mode === "disabled",
    // Older VM backends omit readiness flags. Keep their authenticated inventory check.
    queryVms: mode === "vm" && configured,
    noVmUsers: mode === "vm" && (status.vm_users_enabled === false || vm?.users.length === 0),
  };
}

export interface VmSession {
  run_id: string;
  session_id: string;
  status: string;
}

export interface UserVm {
  docker?: DockerPolicy;
  user_id: string;
  vm_id: string;
  status: string;
  generation: number;
  active_sessions: number;
  pending: number;
  last_used: number;
  sessions: VmSession[];
  resources?: VmResources;
}

export interface VmInventory {
  docker_capabilities?: {
    defaults: DockerPolicy; network: boolean; private_network?: boolean; private_endpoints?: boolean;
    ssh?: boolean; gpu_count: number; root?: boolean;
  };
  instances: UserVm[];
  resource_caps?: VmResources;
  runtimes?: VmExecution["runtime"][];
  can_save_images?: boolean;
  limits: {
    max_vms: number;
    max_sessions: number;
    max_pending: number;
    idle_seconds: number;
    run_seconds: number;
    queue_timeout: number;
    vcpus?: number;
    memory_mib?: number;
    data_gib?: number;
  };
}

export function vmCapabilities(inventory?: VmInventory, dockerBackend = false) {
  if (dockerBackend) return { runtimes: inventory?.runtimes ?? ["docker"] as VmExecution["runtime"][], custom: true };
  const runtimes: VmExecution["runtime"][] = inventory ? inventory.runtimes ?? ["docker"] : ["docker", "native"];
  return { runtimes, custom: !inventory || Boolean(inventory.runtimes && inventory.resource_caps) };
}

export function vmResourceRanges(inventory?: VmInventory) {
  const caps = inventory?.resource_caps;
  return {
    vcpus: { min: 1, max: Math.min(64, caps?.vcpus ?? 64) },
    memory_mib: { min: 512, max: Math.min(262144, caps?.memory_mib ?? 262144) },
    data_gib: { min: 1, max: Math.min(2048, caps?.data_gib ?? 2048) },
  };
}

export function vmCustomResources(inventory?: VmInventory): VmResources {
  const bounds = vmResourceRanges(inventory);
  return {
    vcpus: Math.min(bounds.vcpus.max, inventory?.limits.vcpus ?? 2),
    memory_mib: Math.min(bounds.memory_mib.max, inventory?.limits.memory_mib ?? 4096),
    data_gib: Math.min(bounds.data_gib.max, inventory?.limits.data_gib ?? 10),
  };
}

export function invalidVmResources(resources: VmResources | null, inventory?: VmInventory) {
  const ranges = vmResourceRanges(inventory);
  return (Object.keys(ranges) as (keyof VmResources)[]).filter(key => {
    if (!resources) return false;
    const value = resources[key];
    return !Number.isInteger(value) || value < ranges[key].min || value > ranges[key].max;
  });
}

export interface SandboxImage {
  id: string;
  tags: string[];
  size: number;
  created_at: string;
  managed: boolean;
  source: "upload" | "snapshot";
}

export interface VmImageArchive {
  id: string;
  filename: string;
  size: number;
  tags: string[];
  image_ids: string[];
  created_at: string;
  source?: "upload" | "snapshot";
}

export interface VmImageLibrary {
  images: VmImageArchive[];
  legacy_images: SandboxImage[];
}

export interface SandboxInstance {
  id: string;
  name: string;
  status: string;
  owner_user_id: string;
  image: string;
  created_at: string;
  workspace_scope?: string;
  workspace_id?: string;
  workspace_name?: string;
}

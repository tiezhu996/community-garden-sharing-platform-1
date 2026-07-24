export const APP_NAME = "城市共享菜园管理平台";
export const APP_CODE = "lpcommunitygarden";
export const API_BASE_URL = "/api";
export const FRONTEND_PORT = 28516;
export const BACKEND_PORT = 29516;

export const APP_THEME = {
  paper: "#f1f8f6",
  ink: "#162423",
  accent: "#1b7f82",
  warm: "#c65f44",
  surface: "#d9ece8",
};

export const PLOT_STATUS_AVAILABLE = "available" as const;
export const PLOT_STATUS_LOCKED = "locked" as const;
export const PLOT_STATUS_ADOPTED = "adopted" as const;

export const PLOT_STATUS_LABELS: Record<string, string> = {
  [PLOT_STATUS_AVAILABLE]: "空闲",
  [PLOT_STATUS_LOCKED]: "已锁定",
  [PLOT_STATUS_ADOPTED]: "已认养",
};

export const PLOT_STATUS_TONES: Record<string, string> = {
  [PLOT_STATUS_AVAILABLE]: "success",
  [PLOT_STATUS_LOCKED]: "warning",
  [PLOT_STATUS_ADOPTED]: "info",
};

export const PLOT_FILTER_OPTIONS: { value: string; label: string }[] = [
  { value: "", label: "全部" },
  { value: PLOT_STATUS_AVAILABLE, label: "空闲" },
  { value: PLOT_STATUS_LOCKED, label: "已锁定" },
  { value: PLOT_STATUS_ADOPTED, label: "已认养" },
];

export const APP_STATUS_PENDING = "pending" as const;
export const APP_STATUS_APPROVED = "approved" as const;
export const APP_STATUS_REJECTED = "rejected" as const;

export const APPLICATION_STATUS_LABELS: Record<string, string> = {
  [APP_STATUS_PENDING]: "待审核",
  [APP_STATUS_APPROVED]: "已通过",
  [APP_STATUS_REJECTED]: "已驳回",
};

export const APPLICATION_STATUS_TONES: Record<string, string> = {
  [APP_STATUS_PENDING]: "warning",
  [APP_STATUS_APPROVED]: "success",
  [APP_STATUS_REJECTED]: "danger",
};

export const APPLICATION_FILTER_OPTIONS: { value: string; label: string }[] = [
  { value: "", label: "全部" },
  { value: APP_STATUS_PENDING, label: "待审核" },
  { value: APP_STATUS_APPROVED, label: "已通过" },
  { value: APP_STATUS_REJECTED, label: "已驳回" },
];

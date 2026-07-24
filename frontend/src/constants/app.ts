export const APP_NAME = "城市共享菜园管理平台";
export const APP_CODE = "lpcommunitygarden";
export const API_BASE_URL = "/api";
export const FRONTEND_PORT = 28516;
export const BACKEND_PORT = 29516;

export const PLOT_STATUS_LABELS: Record<string, string> = {
  available: "空闲",
  locked: "已锁定",
  adopted: "已认养",
};

export const PLOT_STATUS_TONES: Record<string, string> = {
  available: "success",
  locked: "warning",
  adopted: "info",
};

export const APP_THEME = {
  paper: "#f1f8f6",
  ink: "#162423",
  accent: "#1b7f82",
  warm: "#c65f44",
  surface: "#d9ece8",
};

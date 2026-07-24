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

// 地块状态与展示文案，前后端状态值保持一致：available / locked / adopted
export const PLOT_STATUS_LABELS: Record<string, string> = {
  available: "空闲",
  locked: "已锁定",
  adopted: "已认养",
};

export const PLOT_STATUS_TAG_TYPE: Record<string, string> = {
  available: "success",
  locked: "warning",
  adopted: "info",
};

export const PLOT_STATUS_FILTERS = [
  { value: "", label: "全部" },
  { value: "available", label: "空闲" },
  { value: "locked", label: "已锁定" },
  { value: "adopted", label: "已认养" },
];

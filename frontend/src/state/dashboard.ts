import { localFeatures, localKpis, operationRecords } from "../data/workbench";
import type { OverviewResponse } from "../types";
import { APP_CODE, APP_NAME } from "../constants/app";

export function createFallbackOverview(): OverviewResponse {
  return {
    appName: APP_NAME,
    appCode: APP_CODE,
    description: "面向城市居民和农场主，提供菜园地块认养、种植管理和农友社交的社区农业平台。",
    features: localFeatures,
    kpis: localKpis,
    records: operationRecords,
  };
}

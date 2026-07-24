OVERVIEW = {
  "appName": "城市共享菜园管理平台",
  "appCode": "lpcommunitygarden",
  "description": "面向城市居民和农场主，提供菜园地块认养、种植管理和农友社交的社区农业平台。",
  "features": [
    {
      "id": 1,
      "title": "菜园地块认养与GIS展示",
      "description": "以地图形式展示共享菜园的地块分布，标注已认养和空闲地块，显示地块面积、土壤类型、日照条件，用户在线选择认养。",
      "status": "已上线",
      "metric": "88%"
    },
    {
      "id": 2,
      "title": "种植计划与作物选择",
      "description": "认养后用户制定种植计划，选择想种的作物（蔬菜/水果/香草），系统根据季节推荐适宜作物，生成预期收获时间线。",
      "status": "排期中",
      "metric": "31 单"
    },
    {
      "id": 3,
      "title": "种植日记图文记录",
      "description": "用户定期上传种植过程的照片和文字记录（播种/浇水/施肥/除虫），生成个人种植日记，其他农友可点赞和评论。",
      "status": "巡检中",
      "metric": "10 项"
    },
    {
      "id": 4,
      "title": "收成预警与采摘提醒",
      "description": "作物接近成熟期时系统自动推送采摘提醒，记录每次采摘重量和品质，生成年度收成统计报表。",
      "status": "优化中",
      "metric": "4 级"
    },
    {
      "id": 5,
      "title": "农友社区交流",
      "description": "开设农友论坛，分享种植经验、病虫害防治方法、食谱创意，组织线下农耕活动（如集体除草/收获节），增强社区归属感。",
      "status": "可导出",
      "metric": "28 条"
    }
  ],
  "kpis": [
    {
      "label": "今日处理",
      "value": "126",
      "trend": "+12%",
      "tone": "primary"
    },
    {
      "label": "预约/订单",
      "value": "73",
      "trend": "+8%",
      "tone": "warm"
    },
    {
      "label": "履约率",
      "value": "89%",
      "trend": "+3%",
      "tone": "cool"
    },
    {
      "label": "待处理",
      "value": "8",
      "trend": "需跟进",
      "tone": "neutral"
    }
  ],
  "records": [
    {
      "key": "lpcommunitygarden-1",
      "name": "菜园地块认养与GIS展示",
      "owner": "运营组",
      "status": "已上线",
      "metric": "88%",
      "priority": "高"
    },
    {
      "key": "lpcommunitygarden-2",
      "name": "种植计划与作物选择",
      "owner": "管理员",
      "status": "排期中",
      "metric": "31 单",
      "priority": "中"
    },
    {
      "key": "lpcommunitygarden-3",
      "name": "种植日记图文记录",
      "owner": "服务台",
      "status": "巡检中",
      "metric": "10 项",
      "priority": "低"
    },
    {
      "key": "lpcommunitygarden-4",
      "name": "收成预警与采摘提醒",
      "owner": "财务组",
      "status": "优化中",
      "metric": "4 级",
      "priority": "高"
    },
    {
      "key": "lpcommunitygarden-5",
      "name": "农友社区交流",
      "owner": "审核组",
      "status": "可导出",
      "metric": "28 条",
      "priority": "中"
    }
  ]
}

def get_overview():
    return OVERVIEW

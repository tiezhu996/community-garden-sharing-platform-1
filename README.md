# 城市共享菜园管理平台

面向城市居民和农场主，提供菜园地块认养、种植管理和农友社交的社区农业平台。

## Docker Compose 快速启动

首次启动前复制环境变量文件：

```bash
cp .env.example .env
docker compose up -d
```

访问地址：

- 前端：http://localhost:28516
- 后端健康检查：http://localhost:29516/health
- API 示例：http://localhost:28516/api/overview

## 项目主要功能

- 菜园地块认养与GIS展示：以地图形式展示共享菜园的地块分布，标注已认养和空闲地块，显示地块面积、土壤类型、日照条件，用户在线选择认养。
- 种植计划与作物选择：认养后用户制定种植计划，选择想种的作物（蔬菜/水果/香草），系统根据季节推荐适宜作物，生成预期收获时间线。
- 种植日记图文记录：用户定期上传种植过程的照片和文字记录（播种/浇水/施肥/除虫），生成个人种植日记，其他农友可点赞和评论。
- 收成预警与采摘提醒：作物接近成熟期时系统自动推送采摘提醒，记录每次采摘重量和品质，生成年度收成统计报表。
- 农友社区交流：开设农友论坛，分享种植经验、病虫害防治方法、食谱创意，组织线下农耕活动（如集体除草/收获节），增强社区归属感。

## 本地开发方式

前端：

```bash
cd frontend
npm install
npm run dev
```

后端：

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 29516
```

## 技术栈

| 分层 | 技术 |
| --- | --- |
| 前端 | Vue 3 + TypeScript、Element Plus、Vite |
| 后端 | FastAPI + Python |
| 数据库 | PostgreSQL |
| 认证 | JWT |
| 依赖 | SQLAlchemy、Pydantic |

## 项目目录结构

```text
.
├── backend/              # 后端服务
├── database/             # 数据库脚本
├── frontend/             # 前端应用
├── docker-compose.yml    # 一键部署编排
├── .env.example          # 环境变量示例
└── README.md
```

## 环境变量说明

| 变量 | 说明 | 默认值 |
| --- | --- | --- |
| COMPOSE_PROJECT_NAME | Compose 项目名，避免中文目录名导致项目名为空 | lpcommunitygarden |
| DB_NAME | 数据库名称 | app |
| DB_USER | 数据库用户 | app |
| DB_PASSWORD | 数据库密码 | app_pwd |
| DB_ROOT_PASSWORD | 数据库 root 密码 | root_pwd |
| JWT_SECRET | JWT 签名密钥 | change_me_to_a_long_random_string |
| FRONTEND_PORT | 前端宿主机端口 | 28516 |
| BACKEND_PORT | 后端宿主机端口 | 29516 |
| DB_PORT | 数据库宿主机端口 | 5432 |

## Docker 部署说明

- 使用 `docker compose up -d` 启动，不需要额外传入 `-p`。
- `docker-compose.yml` 顶层已声明 `name: lpcommunitygarden`，并且 `.env` 包含 `COMPOSE_PROJECT_NAME=lpcommunitygarden`，可在中文目录名下启动。
- 数据库数据保存在命名卷 `db_data` 中，不依赖当前目录名。
- 前端容器由 Nginx 托管静态资源，并把 `/api/` 反向代理到 `backend:29516`。
- 若本地端口冲突，可修改 `.env` 中的 `FRONTEND_PORT`、`BACKEND_PORT`、`DB_PORT`。

常用命令：

```bash
docker compose config --quiet
docker compose ps
docker compose down
```

## License

MIT

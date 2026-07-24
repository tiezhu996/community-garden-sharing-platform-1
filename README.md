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
- 地块列表：http://localhost:28516/api/plots

## 地块认养闭环

首页「地块认养」已从静态展示升级为可用闭环，居民可按状态筛选地块、查看详情并在线提交认养申请：

- 地块状态前后端统一为 `available`（空闲）/ `locked`（已锁定）/ `adopted`（已认养）。
- 地块面积统一使用平方米（字段 `areaSqm`，`areaUnit` 固定为 `m2`）。
- 状态流转：居民提交申请后地块由 `available` 进入 `locked`（锁定态），不直接变为已认养。
- 关键校验：地块必须存在且为空闲（`available`）状态才能认养；同一居民不能对同一地块重复申请（数据库唯一约束兜底）。
- 并发安全：不同居民并发申请同一地块时，通过带条件的原子 `UPDATE`（`WHERE status='available'`）抢占，仅一个申请生效，其余返回 409。

相关接口（`/api` 前缀与去掉前缀两条路径均可用，兼容 nginx / vite 代理链路）：

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/plots?status=available\|locked\|adopted` | 地块列表，支持按状态筛选；无 `status` 返回全部 |
| GET | `/api/plots/{id}` | 单个地块详情 |
| POST | `/api/plots/{id}/adopt` | 提交认养申请，body：`{"residentName","contact?","note?"}`；成功后地块进入 `locked` |

原有 `/overview`、`/api/overview` 总览接口保持兼容不变。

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

> 后端未配置 `DATABASE_URL` / `DB_HOST` 时会自动回退到本地 SQLite（`app.db`），方便脱离 PostgreSQL 独立运行与测试。

## 运行测试

后端接口测试（覆盖状态筛选、认养成功、重复申请拦截、非空闲/不存在地块、参数校验、总览兼容）：

```bash
cd backend
pip install -r requirements.txt httpx pytest
pytest tests -v
```

前端类型检查与构建：

```bash
cd frontend
npm install
npm run build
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

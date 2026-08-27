# AIStartupRadar

AIStartupRadar 是一个本地优先的自动研究系统。它不要求用户输入 URL：Research Agent 会自行规划英、中、日文查询，从 RSS、Hacker News 和可选搜索 API 发现候选内容，经过两阶段本地 Qwen 筛选与分析后，将可靠结果保存到 SQLite，并由 FastAPI + Vue 3 展示。

## V1 能力

- 自动查询规划：LM Studio 中的 Qwen 根据 `config/research_goals.yaml` 生成搜索词。
- 自动来源：配置化 RSS、Hacker News Top/New/Ask/Show，以及可选 Brave Search。
- 两阶段过滤：元数据快速评分后才抓正文、执行完整分析。
- 事实约束：文章未明确说明的收入、定价、创始人、技术等返回 `null` 或 `[]`。
- 双重去重：规范化 URL（移除 tracking 参数）和 SHA-256 正文哈希。
- 资源限制：LLM 串行调用、受限 HTTP 并发配置、单轮查询/候选/文章/LLM 调用上限、正文截断。
- 可观察性：运行历史、查询、来源、保存文章、逐篇错误及 Agent 状态。
- 没有 URL 输入、导入 URL 或手工文章分析页面。

## 环境要求

- macOS（目标设备：Apple M3 / 16GB）
- Python 3.11+
- Node.js 20+
- LM Studio，已加载 Qwen3 8B MLX 4-bit，并启动 OpenAI Compatible Server

## 第一次设置

```bash
cp backend/.env.example backend/.env

cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cd ../frontend
npm install
```

如果使用 Brave Search，在 `backend/.env` 设置：

```env
SEARCH_PROVIDER=brave
BRAVE_SEARCH_API_KEY=your-key
```

没有 API Key 时保持 `SEARCH_PROVIDER=none`；RSS 和 Hacker News 仍会正常运行。

## 启动

### Terminal 1 — LM Studio

1. 加载 `Qwen3 8B MLX 4-bit`。
2. 打开 Developer / Local Server。
3. 在 `http://localhost:1234/v1` 启动服务。

如未设置 `LLM_MODEL`，后端会调用 `/v1/models` 自动使用当前加载的第一个模型。

### Terminal 2 — Backend

```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload
```

API 文档：<http://localhost:8000/docs>

### Terminal 3 — Frontend

```bash
cd frontend
npm run dev
```

打开 <http://localhost:5173>。

### Terminal 4 — 自动 Scheduler

```bash
cd backend
source .venv/bin/activate
python scripts/run_scheduler.py
```

Scheduler 是独立进程，避免 `uvicorn --reload` 创建重复任务。启动后立即运行一次，之后按 `AGENT_INTERVAL_HOURS`（默认 6 小时）运行。跨进程文件锁和 APScheduler 的 `max_instances=1` 会阻止重复 Research Run。

## 手工执行一次完整研究

```bash
cd backend
source .venv/bin/activate
python scripts/run_agent.py
```

也可以在 `/agent` 页面点击“立即研究”。这会启动整轮自动发现，不会导入单个 URL。

## 配置

- `config/research_goals.yaml`：长期研究主题、关注维度和语言。
- `config/sources.yaml`：RSS 和 Hacker News 来源。
- `config/agent.yaml`：单轮资源上限、Stage A 阈值和正文长度。
- `backend/.env`：LM Studio、数据库、Scheduler 和 Search Provider。

默认 SQLite 位于 `data/startup_radar.db`。Settings 页面仅显示配置；V1 不从浏览器修改本地文件。

## 验证

```bash
cd backend
source .venv/bin/activate
python -m compileall .
pytest
python scripts/run_agent.py

cd ../frontend
npm run lint
npm run build
```

真实 Agent 运行依赖 LM Studio 和网络。单元测试包含 mock Search、mock LLM 和 mock 网页抓取的端到端流水线，因此可以在没有外部服务时验证查询、筛选、分析、去重和 SQLite 保存。

## 关键目录

```text
AIStartupRadar/
├── backend/app/agents/       # QueryPlanner 与 ResearchAgent
├── backend/app/collectors/   # RSS、Hacker News、SearchProvider
├── backend/app/llm/          # LM Studio 客户端与两阶段分析
├── backend/app/tools/        # 网页提取、URL 与哈希工具
├── backend/app/api/          # FastAPI 端点
├── backend/scripts/          # 一次性 Agent 与独立 Scheduler
├── backend/tests/            # 单元及端到端 mock 测试
├── config/                   # 研究目标、来源和资源限制
├── data/                     # SQLite 数据
└── frontend/src/             # Vue 3 情报网站
```

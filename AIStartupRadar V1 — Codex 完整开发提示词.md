# AIStartupRadar V1 开发任务

你是一名资深全栈架构师、Python 工程师、Vue 3 工程师和 AI Agent 工程师。

请直接在当前项目目录中开发一个完整、可以实际运行的项目。

项目名称：

```text
AIStartupRadar
```

这是一个运行在我自己的 MacBook 上的：

> **AI 创业 / 一人公司 / 独立开发者 / AI SaaS 情报收集与分析系统**

我的电脑环境：

```text
MacBook Air
Apple M3
16GB Unified Memory
macOS
```

本地大模型通过 LM Studio 运行。

主要模型计划使用：

```text
Qwen3 8B
MLX 4-bit
```

LM Studio 提供 OpenAI Compatible API：

```text
http://localhost:1234/v1
```

---

# 一、开发目标

请开发两个主要部分：

```text
AIStartupRadar
│
├── backend
│   └── Python
│
└── frontend
    └── Vue 3 + TypeScript
```

其中：

## Backend

负责：

- 调用本地大模型
- 获取网页
- 提取文章正文
- AI 分析
- AI 分类
- AI 评分
- SQLite 数据库存储
- 提供 REST API
- 为以后 AI Agent 扩展预留结构

## Frontend

负责：

- 展示收集到的创业情报
- 查看文章
- 搜索
- 分类过滤
- 查看 AI 分析结果
- 查看创业机会评分
- 手工输入 URL 让系统分析
- Dashboard 数据统计

---

# 二、第一原则

这是 V1。

请优先保证：

```text
简单
清晰
可靠
可以运行
容易维护
容易继续扩展
```

不要一开始引入不必要的复杂框架。

V1 暂时不要使用：

```text
LangGraph
LangChain
Celery
Redis
Kafka
Docker
Kubernetes
PostgreSQL
Milvus
Pinecone
Weaviate
```

第一版使用：

```text
Python
FastAPI
SQLAlchemy
SQLite
Pydantic
OpenAI Python SDK
requests/httpx
trafilatura
BeautifulSoup
Vue 3
TypeScript
Pinia
Vue Router
```

如果实际开发过程中发现某个库不需要，就不要强行使用。

---

# 三、系统整体架构

请按照下面结构实现：

```text
                   Internet
                      │
                      ▼
               Web Collector
                      │
                      ▼
             Article Extractor
                      │
                      ▼
                AI Analyzer
                      │
                      ▼
          LM Studio Local API
                      │
                      ▼
                 Qwen3 8B
                      │
                      ▼
             Structured JSON
                      │
                      ▼
                   SQLite
                      │
                      ▼
                  FastAPI
                      │
                      ▼
                 Vue 3 Web
```

---

# 四、项目目录

请创建合理、清晰的项目目录。

建议：

```text
AIStartupRadar/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   │
│   │   ├── api/
│   │   │   ├── articles.py
│   │   │   ├── import_article.py
│   │   │   ├── stats.py
│   │   │   └── settings.py
│   │   │
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   └── logging.py
│   │   │
│   │   ├── llm/
│   │   │   ├── client.py
│   │   │   ├── prompts.py
│   │   │   └── analyzer.py
│   │   │
│   │   ├── collectors/
│   │   │   ├── web_collector.py
│   │   │   └── article_extractor.py
│   │   │
│   │   ├── models/
│   │   │   ├── article.py
│   │   │   └── analysis.py
│   │   │
│   │   ├── schemas/
│   │   │   └── article.py
│   │   │
│   │   ├── services/
│   │   │   └── article_service.py
│   │   │
│   │   └── database/
│   │       ├── database.py
│   │       └── init_db.py
│   │
│   ├── scripts/
│   │   ├── import_url.py
│   │   └── test_llm.py
│   │
│   ├── tests/
│   │
│   ├── requirements.txt
│   ├── .env.example
│   └── README.md
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── views/
│   │   ├── stores/
│   │   ├── router/
│   │   ├── types/
│   │   └── utils/
│   ├── package.json
│   └── README.md
│
├── data/
│   └── .gitkeep
│
├── docs/
│   └── architecture.md
│
├── .gitignore
└── README.md
```

目录可以根据实际情况稍作调整，但是必须保持职责清晰。

---

# 五、Python 后端

使用：

```text
Python 3.12+
FastAPI
SQLAlchemy
SQLite
Pydantic
```

---

# 六、本地 LLM

本地 AI 使用 LM Studio。

默认：

```text
Base URL:
http://localhost:1234/v1
```

通过：

```python
from openai import OpenAI
```

调用。

但是：

**不要把模型名称写死在代码里。**

所有配置放入：

```text
.env
```

例如：

```text
LM_STUDIO_BASE_URL=http://localhost:1234/v1
LM_STUDIO_API_KEY=lm-studio
LLM_MODEL=
DATABASE_URL=sqlite:///../data/startup_radar.db
```

如果 `LLM_MODEL` 没有设置：

优先通过：

```text
GET /v1/models
```

获得当前 LM Studio 已加载模型。

如果只有一个模型，可以自动使用它。

同时允许用户通过 `.env` 手工指定模型。

---

# 七、首先实现 LLM 连通测试

建立：

```text
backend/scripts/test_llm.py
```

运行：

```bash
python scripts/test_llm.py
```

程序需要：

1. 检查 LM Studio 是否启动
2. 查询模型列表
3. 找到模型
4. 给模型发送简单问题
5. 输出回答
6. 清楚显示成功或者失败

例如：

```text
✓ LM Studio connected
✓ Model found: ...
✓ LLM response successful
```

如果 LM Studio 没启动：

不要出现难懂的大段 traceback。

输出：

```text
Cannot connect to LM Studio.

Please start LM Studio Local Server:

http://localhost:1234
```

---

# 八、网页获取模块

实现：

```python
fetch_url(url)
```

输入：

```text
URL
```

输出：

```text
HTML
HTTP Status
Final URL
```

需要：

- timeout
- User-Agent
- HTTP 错误处理
- redirect 支持
- 网络异常处理

不要因为一个网站失败导致整个程序崩溃。

---

# 九、网页正文抽取

优先使用：

```text
trafilatura
```

提取：

```text
title
content
author
date
```

如果 Trafilatura 提取不到标题：

再使用：

```text
BeautifulSoup
```

从：

```html
<title>
<meta property="og:title">
```

等地方尝试获得标题。

正文为空或者过短时：

返回明确错误。

V1 暂时不需要 Playwright。

但是代码结构应该允许未来加入：

```text
PlaywrightCollector
```

处理 JavaScript 网站。

---

# 十、AI 分析

这是整个项目最重要的部分。

创建：

```text
ArticleAnalyzer
```

输入：

```text
URL
title
正文
```

交给本地 Qwen 分析。

---

# 十一、AI 的分析目标

AI 需要判断文章是否和以下内容相关：

```text
AI Startup
AI SaaS
AI Agent
Solo Founder
One-person Company
Indie Hacker
Micro SaaS
Bootstrapped Startup
AI Product
AI Entrepreneurship
个人开发
一人公司
AI 创业
独立开发者
AI SaaS
```

如果只是普通 AI 新闻：

例如：

```text
OpenAI 发布某模型
NVIDIA 发布 GPU
某学术论文
```

但没有明显创业价值：

应该降低 relevance 和 opportunity score。

---

# 十二、AI 输出必须结构化

使用 Pydantic 定义结构。

例如：

```python
class ArticleAnalysis(BaseModel):

    relevant: bool

    category: str | None = None

    company_name: str | None = None

    founder_name: str | None = None

    product_name: str | None = None

    summary: str

    business_model: str | None = None

    target_customer: str | None = None

    pricing: str | None = None

    revenue: str | None = None

    technology: list[str] = []

    customer_acquisition: list[str] = []

    key_insights: list[str] = []

    solo_founder: bool | None = None

    solo_developer_score: int

    opportunity_score: int

    confidence_score: int

    reason: str
```

评分范围：

```text
1 ～ 10
```

---

# 十三、特别重要：禁止 AI 编造信息

System Prompt 必须明确告诉模型：

如果文章里没有提到：

```text
收入
创始人
技术
价格
用户数量
MRR
ARR
融资
```

不要猜。

必须：

```text
null
```

或者空数组。

例如文章没有收入：

错误：

```json
"revenue": "$10,000 MRR"
```

正确：

```json
"revenue": null
```

AI 总结必须区分：

```text
文章明确事实
```

和：

```text
AI 判断
```

---

# 十四、创业评分

## solo_developer_score

表示：

> 一个人或者极小团队开发类似产品的可行性。

评分参考：

```text
1 = 几乎不可能
5 = 有较大难度
8 = 比较适合
10 = 极其适合个人开发者
```

考虑：

```text
开发规模
基础设施
AI API
前端复杂度
数据要求
运营成本
法规
客户支持
销售难度
```

---

# 十五、opportunity_score

表示：

> 对个人 AI 创业者来说，类似方向当前是否值得关注。

考虑：

```text
市场需求
收费能力
竞争
开发成本
获客难度
AI 能否产生明显价值
是否容易快速做 MVP
```

---

# 十六、数据库

使用：

```text
SQLite
```

数据库：

```text
data/startup_radar.db
```

至少建立：

```text
articles
```

表。

建议字段：

```text
id

url
final_url

title
author

source

published_at
collected_at
updated_at

content

relevant
category

company_name
founder_name
product_name

summary
business_model
target_customer
pricing
revenue

technology
customer_acquisition
key_insights

solo_founder

solo_developer_score
opportunity_score
confidence_score

analysis_reason

content_hash

analysis_status
analysis_error
```

数组可以先以 JSON 字符串或者 SQLAlchemy JSON 方式存储。

---

# 十七、去重

必须实现。

至少使用：

```text
URL UNIQUE
```

同时计算：

```text
SHA256(content)
```

作为：

```text
content_hash
```

如果：

```text
URL 不同
```

但：

```text
content_hash 相同
```

应识别为可能重复内容。

---

# 十八、导入单篇网页

建立：

```text
backend/scripts/import_url.py
```

运行：

```bash
python scripts/import_url.py "https://example.com/article"
```

完整流程：

```text
URL
 ↓
获取网页
 ↓
提取正文
 ↓
调用本地 Qwen
 ↓
获得结构化 JSON
 ↓
验证 Pydantic
 ↓
保存 SQLite
 ↓
输出结果
```

输出类似：

```text
Article imported successfully

Title:
...

Relevant:
YES

Category:
AI SaaS

Company:
...

Solo Developer Score:
8/10

Opportunity Score:
9/10

Database ID:
23
```

---

# 十九、FastAPI

提供 REST API。

至少实现：

```text
GET /api/health
```

返回：

```json
{
  "status": "ok"
}
```

---

实现：

```text
GET /api/llm/status
```

返回：

```json
{
  "connected": true,
  "model": "..."
}
```

---

实现：

```text
GET /api/articles
```

支持：

```text
page
page_size
keyword
category
relevant
min_opportunity_score
min_solo_score
sort
```

---

实现：

```text
GET /api/articles/{id}
```

查看文章详情。

---

实现：

```text
POST /api/articles/import
```

Request：

```json
{
  "url": "https://..."
}
```

执行：

```text
抓取
→
分析
→
保存
```

---

实现：

```text
DELETE /api/articles/{id}
```

用于删除错误数据。

---

实现：

```text
POST /api/articles/{id}/reanalyze
```

重新使用 AI 分析文章。

---

实现：

```text
GET /api/stats
```

至少返回：

```json
{
  "total_articles": 100,
  "relevant_articles": 70,
  "high_opportunity_articles": 20,
  "solo_friendly_articles": 15,
  "today_added": 8
}
```

---

# 二十、Swagger

FastAPI Swagger 必须可以使用：

```text
http://localhost:8000/docs
```

---

# 二十一、CORS

开发模式允许：

```text
http://localhost:5173
```

访问 FastAPI。

---

# 二十二、前端技术

使用：

```text
Vue 3
TypeScript
Vite
Vue Router
Pinia
```

UI 风格：

```text
现代
简洁
偏专业研究工具
信息密度适中
桌面优先
响应式
```

不要做花哨动画。

这是：

> AI 创业研究工作台

而不是营销网站。

---

# 二十三、前端布局

推荐：

```text
┌──────────────────────────────────────────┐
│ AIStartupRadar                           │
├─────────────┬────────────────────────────┤
│ Dashboard   │                            │
│ Articles    │        Main Content        │
│ Opportunity │                            │
│ Import URL  │                            │
│ Settings    │                            │
└─────────────┴────────────────────────────┘
```

---

# 二十四、Dashboard

建立：

```text
/dashboard
```

显示：

```text
全部文章
相关创业文章
高价值机会
适合个人开发
今日新增
```

并展示：

```text
最近收集文章
Top Opportunity
Top Solo Developer Opportunities
```

---

# 二十五、Articles 页面

建立：

```text
/articles
```

使用表格或者卡片形式。

显示：

```text
Title
Category
Company
Revenue
Solo Score
Opportunity Score
Collected Date
```

支持：

```text
关键词搜索
分类筛选
最低机会分
最低个人开发分
排序
分页
```

---

# 二十六、评分显示

评分要醒目。

例如：

```text
Solo
████████░░ 8.0

Opportunity
█████████░ 9.0
```

或者简单 Badge：

```text
Solo 8.0
Opportunity 9.0
```

---

# 二十七、文章详情

URL：

```text
/articles/:id
```

显示：

## 基础信息

```text
Title
URL
Source
Published Date
Collected Date
```

## 项目信息

```text
Company
Founder
Product
Category
Solo Founder
```

## AI Summary

显示 AI 摘要。

## Business Model

显示商业模式。

## Revenue

显示收入数据。

## Pricing

显示定价。

## Target Customer

显示目标用户。

## Technology

Tag 形式。

## Customer Acquisition

展示获客方法。

## Key Insights

列表显示。

## Scores

```text
Solo Developer Score
Opportunity Score
Confidence Score
```

## AI Reasoning Summary

显示：

```text
analysis_reason
```

这里不是模型隐藏思维链，只显示模型生成的简短判断理由。

## Original Article

允许：

```text
展开 / 收起
```

查看保存的正文。

---

# 二十八、Import URL 页面

建立：

```text
/import
```

页面非常重要。

提供一个：

```text
URL 输入框
```

按钮：

```text
Analyze & Import
```

用户输入：

```text
https://some-site.com/article
```

点击以后：

```text
Frontend
↓
POST /api/articles/import
↓
Python
↓
下载网页
↓
Qwen
↓
SQLite
↓
返回结果
```

界面需要显示：

```text
Fetching article...
Extracting content...
Analyzing with local AI...
Saving...
```

如果后端目前无法返回阶段性进度，可以先显示统一的：

```text
Analyzing article...
```

不要为了 V1 强行实现 WebSocket。

成功以后：

自动跳转：

```text
/articles/{id}
```

---

# 二十九、Opportunity 页面

建立：

```text
/opportunities
```

默认筛选：

```text
relevant = true
opportunity_score >= 7
```

优先按照：

```text
opportunity_score DESC
```

排序。

显示：

```text
产品
公司
商业模式
Solo Score
Opportunity Score
为什么值得关注
```

这是这个项目以后最重要的页面之一。

---

# 三十、Settings 页面

建立：

```text
/settings
```

显示：

```text
Backend Status
Database Status
LM Studio Status
Current Model
LM Studio Base URL
```

V1 可以只读。

不用先实现修改 `.env`。

---

# 三十一、API 客户端

前端所有 API 调用集中管理。

例如：

```text
src/api/client.ts
src/api/articles.ts
src/api/stats.ts
```

不要在每个 Vue 页面里到处直接写：

```text
fetch(...)
```

---

# 三十二、TypeScript 类型

建立：

```text
src/types/article.ts
```

定义：

```text
Article
ArticleAnalysis
ArticleListResponse
Stats
LLMStatus
```

避免大量：

```text
any
```

---

# 三十三、异常处理

整个系统必须认真处理错误。

例如：

```text
LM Studio 没启动
```

页面显示：

```text
Local AI is unavailable.

Please start LM Studio Local Server.
```

而不是：

```text
500 Internal Server Error
```

---

网页抓取失败：

```text
Unable to fetch this URL.
```

正文无法提取：

```text
Article content could not be extracted.
```

AI JSON 解析失败：

尝试有限次数修复。

例如：

```text
最多重试 2 次
```

不要无限循环。

---

# 三十四、日志

Python 后端加入基础 logging。

例如：

```text
INFO  Fetching URL...
INFO  Article extracted...
INFO  Calling local LLM...
INFO  Analysis completed...
INFO  Saving article...
```

错误：

```text
ERROR ...
```

不要打印：

```text
API Key
完整敏感配置
```

---

# 三十五、测试

至少实现基础测试。

重点：

```text
数据库初始化
Article schema
Article service
网页解析
API health
```

对 LLM 的测试不要要求 CI 一定启动 LM Studio。

使用：

```text
mock
```

或者将其标记为 integration test。

---

# 三十六、开发启动脚本

最好提供方便的启动方式。

例如根目录：

```text
scripts/
```

或者 README 告诉我：

终端 1：

```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload
```

终端 2：

```bash
cd frontend
npm run dev
```

之后：

```text
Frontend
http://localhost:5173

Backend
http://localhost:8000

Swagger
http://localhost:8000/docs

LM Studio
http://localhost:1234
```

---

# 三十七、README

请写完整：

```text
README.md
```

包括：

1. 项目是什么
2. 系统架构
3. 环境要求
4. Python 安装方法
5. Node 安装方法
6. LM Studio 配置
7. Qwen 模型配置
8. `.env` 创建方法
9. 初始化数据库
10. Backend 启动方法
11. Frontend 启动方法
12. 如何导入第一个 URL
13. 常见问题
14. LM Studio 无法连接怎么办
15. 如何切换模型

README 必须让一个第一次打开这个项目的人，也能按照步骤运行。

---

# 三十八、.env.example

必须提供：

```text
backend/.env.example
```

例如：

```env
LM_STUDIO_BASE_URL=http://localhost:1234/v1
LM_STUDIO_API_KEY=lm-studio

# Leave empty to automatically use the loaded LM Studio model
LLM_MODEL=

DATABASE_URL=sqlite:///../data/startup_radar.db

LLM_TEMPERATURE=0.2
LLM_MAX_TOKENS=3000
```

实际参数如果当前 SDK 不支持，可以适当调整。

---

# 三十九、Git

建立：

```text
.gitignore
```

不要提交：

```text
.venv
node_modules
.env
*.db
__pycache__
dist
.DS_Store
```

但是保留：

```text
.env.example
```

---

# 四十、代码质量要求

请遵循：

```text
SOLID 的基本思想
职责分离
合理类型
清晰命名
避免重复代码
避免过度设计
```

Python 尽量：

```text
type hints
Pydantic
dependency injection
```

TypeScript 避免：

```text
any
```

---

# 四十一、不要只生成代码

非常重要。

你是 Coding Agent。

请：

```text
创建文件
↓
安装依赖
↓
运行程序
↓
运行测试
↓
检查错误
↓
修复错误
↓
再次测试
```

不要写完代码以后直接告诉我：

```text
开发完成
```

而实际上从来没有运行过。

---

# 四十二、你的工作方式

按照下面阶段开发。

## Phase 1

检查当前目录。

如果已经有代码：

先理解现有代码。

不要未经判断删除原有代码。

---

## Phase 2

建立：

```text
Backend
Database
LLM Client
```

先确保：

```text
FastAPI 可以启动
SQLite 可以创建
LM Studio 可以检测
```

---

## Phase 3

实现：

```text
URL
→
网页
→
正文
→
AI
→
JSON
→
SQLite
```

确保：

```text
import_url.py
```

可以运行。

---

## Phase 4

完成所有必要 FastAPI API。

使用：

```text
Swagger
```

测试。

---

## Phase 5

开发 Vue 前端。

首先完成：

```text
Dashboard
Articles
Article Detail
Import URL
Opportunities
Settings
```

---

## Phase 6

Frontend / Backend 联调。

确认：

```text
Vue
↓
FastAPI
↓
SQLite
↓
LM Studio
↓
Qwen
```

可以完整跑通。

---

## Phase 7

执行测试。

修复：

```text
Python errors
TypeScript errors
ESLint errors
API errors
CORS errors
database errors
```

---

# 四十三、不要在目前实现这些功能

V1 暂时不要实现：

```text
Google 自动搜索
Bing 自动搜索
RSS
Reddit
Hacker News
GitHub Search
定时任务
Agent Tool Calling
RAG
Embedding
Vector Database
Cloud LLM
用户登录
权限管理
云部署
付费系统
```

但是架构必须允许以后逐步加入。

---

# 四十四、V1 最核心的验收场景

最终我应该能够这样操作：

### Step 1

启动 LM Studio。

加载：

```text
Qwen3 8B MLX 4-bit
```

开启 Local Server。

---

### Step 2

启动 Python：

```bash
uvicorn app.main:app --reload
```

---

### Step 3

启动 Vue：

```bash
npm run dev
```

---

### Step 4

打开：

```text
http://localhost:5173
```

---

### Step 5

进入：

```text
Import URL
```

---

### Step 6

输入一篇创业文章 URL。

---

### Step 7

点击：

```text
Analyze & Import
```

---

### Step 8

Python 自动：

```text
访问网页
↓
提取正文
↓
调用本地 Qwen
↓
分析创业信息
↓
生成 JSON
↓
写入 SQLite
```

---

### Step 9

网页自动进入文章详情。

显示：

```text
标题

公司
创始人
产品

AI Summary

Business Model

Target Customer

Pricing

Revenue

Technology

Customer Acquisition

Solo Developer Score

Opportunity Score

AI 分析理由
```

---

### Step 10

关闭浏览器、重新打开。

以前的数据依然存在。

---

# 四十五、V1 完成标准

只有下面全部满足才算完成：

```text
[ ] Backend 可以启动

[ ] Frontend 可以启动

[ ] SQLite 自动初始化

[ ] LM Studio 可以检测

[ ] Python 可以调用 Qwen

[ ] 能获取普通文章 URL

[ ] 能提取正文

[ ] Qwen 可以返回结构化分析

[ ] Pydantic 可以验证 AI 输出

[ ] 分析可以保存 SQLite

[ ] GET /api/articles 正常

[ ] GET /api/articles/{id} 正常

[ ] POST /api/articles/import 正常

[ ] Dashboard 正常显示数据

[ ] Articles 页面正常

[ ] Article Detail 页面正常

[ ] Import URL 正常

[ ] Opportunities 页面正常

[ ] Settings 可以看到 LM Studio 状态

[ ] Vue 和 FastAPI 联调成功

[ ] 刷新以后 SQLite 数据仍然存在

[ ] Python 基础测试通过

[ ] Vue production build 成功

[ ] README 完整
```

---

# 四十六、开发过程中请主动解决问题

如果遇到小型技术决策：

不要停止开发询问我。

自己选择合理方案继续。

例如：

```text
具体 Pydantic 字段类型
SQLAlchemy 写法
Vue component 拆分
CSS 布局
异常 class
API response schema
```

这些请自主决定。

只有遇到：

```text
需要付费服务
需要账号密码
需要 API Key
可能删除重要数据
会大幅改变项目需求
```

才停止并告诉我。

---

# 四十七、测试要求

完成代码以后必须实际执行：

Python：

```bash
python -m compileall .
```

如果有 pytest：

```bash
pytest
```

Frontend：

```bash
npm run build
```

如果配置：

```bash
npm run lint
```

请修复你发现的问题。

---

# 四十八、最终报告

全部完成以后，不要给我长篇重复代码。

给我一个简洁报告：

```text
1. 完成了什么

2. 项目目录

3. Backend 启动方法

4. Frontend 启动方法

5. LM Studio 应该如何设置

6. 如何导入第一篇文章

7. 已运行哪些测试

8. 测试结果

9. 目前还有哪些已知限制

10. 下一阶段建议
```

---

# 四十九、未来方向

V1 完成以后，未来版本将逐步加入：

```text
V1.1
RSS

V1.2
Hacker News

V1.3
Reddit

V1.4
Search API

V1.5
自动定时收集

V2
AI Agent Tool Calling

V2.1
Embedding

V2.2
RAG

V2.3
创业项目相似度分析

V2.4
AI 自动发现创业机会

V3
个人技能匹配
Founder Fit Score

V4
本地 Qwen + 云端 GPT/Claude/Gemini 混合研究
```

因此当前代码要保持可扩展，但是：

> 不要提前开发这些功能。

---

# 五十、现在开始

现在请直接开始工作。

第一步先：

```text
1. 检查当前项目目录
2. 给出非常简短的实施计划
3. 创建项目结构
4. 开发 Backend
5. 开发 Frontend
6. 实际运行和测试
7. 遇到错误自己修复
8. 完成 V1 闭环
```

不要只告诉我“应该怎么做”。

**直接创建和修改代码，执行命令，运行测试并完成可以实际运行的 AIStartupRadar V1。**
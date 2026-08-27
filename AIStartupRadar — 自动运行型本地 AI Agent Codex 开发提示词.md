# AIStartupRadar 自动研究 Agent — Codex 开发任务

你是一名资深 AI Agent 架构师、Python 工程师和 Vue 3 全栈工程师。

请直接在当前目录开发一个可以实际运行的项目：

```text
AIStartupRadar
```

这是一个运行在本地 MacBook 上的：

> AI 创业 / 一人公司 / AI SaaS / 独立开发者自动情报收集与分析系统。

电脑：

```text
MacBook Air
Apple M3
16GB Unified Memory
macOS
```

本地大模型：

```text
Qwen3 8B
MLX 4-bit
```

通过 LM Studio 提供 OpenAI Compatible API：

```text
http://localhost:1234/v1
```

---

# 一、最重要的产品要求

这个系统不是让用户手工输入 URL。

不要开发：

```text
URL 输入框
Import URL 页面
手工 Article Import
```

系统必须能够：

```text
自动启动
↓
自动寻找信息
↓
自动决定哪些内容值得进一步读取
↓
自动访问网页
↓
自动提取文章正文
↓
本地 LLM 自动分析
↓
自动判断是否值得保存
↓
自动去重
↓
自动写入 SQLite
↓
自动继续寻找下一批信息
```

前台网站只负责：

```text
查看
搜索
筛选
排序
统计
查看研究结果
查看 Agent 运行状态
```

---

# 二、核心系统架构

实现：

```text
                  Scheduler
                      │
                      ▼
              Research Agent
                      │
          ┌───────────┼───────────┐
          ▼           ▼           ▼
      RSS/API     Search API    Websites
          │           │           │
          └───────────┼───────────┘
                      ▼
               Candidate URLs
                      │
                      ▼
               Web Collector
                      │
                      ▼
              Content Extractor
                      │
                      ▼
                Local Qwen
                      │
            ┌─────────┼─────────┐
            ▼         ▼         ▼
         判断相关性   总结     创业评分
            │
            ▼
          去重
            │
            ▼
         SQLite
            │
            ▼
         FastAPI
            │
            ▼
          Vue 3
```

---

# 三、V1 数据来源

V1 不要依赖用户输入 URL。

优先实现以下自动来源：

## 1. RSS

实现 RSS Collector。

支持配置多个 RSS Feed。

RSS Feed 地址放在配置文件中，例如：

```yaml
feeds:

  - name: TechCrunch
    url: ...

  - name: Indie Hackers
    url: ...

  - name: AI News
    url: ...
```

不要把 Feed 地址散落在代码中。

---

## 2. Hacker News

使用 Hacker News API。

Agent 自动获取：

```text
Top Stories
New Stories
Ask HN
Show HN
```

重点关注：

```text
AI
startup
SaaS
solo founder
indie
bootstrapped
agent
LLM
automation
developer tool
```

---

## 3. 搜索接口

设计统一接口：

```python
class SearchProvider:
    def search(self, query: str) -> list[SearchResult]:
        ...
```

V1 可以先实现一个容易配置的 Search Provider。

例如未来可以接：

```text
Brave Search API
Serper
Tavily
Bing
Google Custom Search
```

不要让 Agent 强依赖某一个搜索服务。

如果 API Key 没有配置：

系统仍然必须能够通过：

```text
RSS
Hacker News
```

继续运行。

---

# 四、Agent 需要自己生成搜索关键词

不要只使用固定关键词。

实现：

```text
QueryPlanner
```

本地 Qwen 根据研究目标自动生成搜索关键词。

例如系统的长期目标：

```text
寻找：

一人公司
AI 创业
AI SaaS
独立开发者
Micro SaaS
Bootstrap Startup
AI Agent 产品
快速增长的小型 AI 产品
真实收入案例
MRR / ARR 案例
个人开发者产品
低成本 AI 生意
```

Qwen 可以生成：

```text
"solo founder" AI SaaS revenue

"AI startup" "$10k MRR"

"bootstrapped AI SaaS"

"one person startup" AI

"indie hacker" AI revenue

"AI agent startup" revenue

"micro SaaS" AI founder

AI 独立开发者 收入

AI 一人公司 SaaS

AI 個人開発 SaaS
```

至少支持：

```text
English
Chinese
Japanese
```

---

# 五、研究 Agent

建立：

```text
backend/app/agents/research_agent.py
```

主要流程：

```text
START
  │
  ▼
Load Research Goals
  │
  ▼
Generate Queries
  │
  ▼
Search Sources
  │
  ▼
Merge Results
  │
  ▼
Remove Known URLs
  │
  ▼
Rank Candidates
  │
  ▼
Fetch Best Candidates
  │
  ▼
Extract Content
  │
  ▼
Analyze with Local LLM
  │
  ▼
Relevant?
 │    │
NO   YES
 │    │
 ▼    ▼
Skip  Save
       │
       ▼
   Continue
```

Agent 不能无限循环。

每次运行设置明确限制：

```text
max_search_queries
max_candidates
max_articles_per_run
max_llm_calls
```

例如：

```text
max_search_queries = 10
max_candidates = 50
max_articles_per_run = 20
```

这些都放入配置文件。

---

# 六、本地 LLM 的职责

Qwen 不直接“访问互联网”。

Qwen 负责决策和分析。

真正访问互联网的是 Python Tool。

职责分离如下：

```text
Qwen
│
├─ Generate Queries
├─ Candidate Ranking
├─ Relevance Classification
├─ Article Analysis
├─ Opportunity Scoring
└─ Summary

Python
│
├─ Search API
├─ RSS
├─ Hacker News API
├─ HTTP Request
├─ HTML Parsing
├─ Database
└─ Scheduler
```

---

# 七、Tool 设计

即使 V1 暂时不完全使用 Tool Calling，也请将功能封装成 Tools。

例如：

```python
search_web(query)

fetch_rss()

fetch_hackernews()

fetch_page(url)

extract_article(html)

check_duplicate(url, content_hash)

save_article(article)

search_database(query)

get_recent_articles()
```

以后能够很容易改成真正的 Tool Calling Agent。

---

# 八、LLM 客户端

实现：

```text
backend/app/llm/client.py
```

使用：

```python
from openai import OpenAI
```

连接：

```text
http://localhost:1234/v1
```

配置：

```env
LM_STUDIO_BASE_URL=http://localhost:1234/v1
LM_STUDIO_API_KEY=lm-studio
LLM_MODEL=
```

如果没有设置 `LLM_MODEL`：

自动调用：

```text
/v1/models
```

查找当前已加载模型。

---

# 九、AI 分析结果

每一篇保存的内容至少包含：

```python
class ArticleAnalysis(BaseModel):

    relevant: bool

    category: str | None

    company_name: str | None
    founder_name: str | None
    product_name: str | None

    summary: str

    business_model: str | None
    target_customer: str | None

    pricing: str | None
    revenue: str | None

    technology: list[str]

    customer_acquisition: list[str]

    key_insights: list[str]

    solo_founder: bool | None

    solo_developer_score: int

    opportunity_score: int

    confidence_score: int

    reason: str
```

评分：

```text
1 ～ 10
```

---

# 十、严格禁止 AI 编造

如果文章没有提到：

```text
收入
价格
创始人
用户数量
MRR
ARR
融资
技术栈
```

必须返回：

```text
null
```

或：

```text
[]
```

不要猜测。

---

# 十一、候选文章两阶段过滤

为了减少本地 M3 的计算压力，不要所有网页都执行完整分析。

设计：

## Stage A — 快速筛选

输入：

```text
title
description
source
```

输出：

```json
{
  "relevant": true,
  "score": 8
}
```

只有：

```text
score >= configurable threshold
```

才抓取全文。

---

## Stage B — 深度分析

抓正文以后使用完整 ArticleAnalyzer。

这样：

```text
100 个候选
↓
Qwen 快速筛选
↓
20 个
↓
下载正文
↓
Qwen 深度分析
↓
保存 5～15 个
```

---

# 十二、数据库

使用：

```text
SQLite
```

数据库：

```text
data/startup_radar.db
```

至少创建：

```text
articles
research_runs
search_queries
sources
```

---

# 十三、articles

字段包括：

```text
id

url
final_url

title
author
source

published_at
collected_at

content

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

discovery_query

created_at
updated_at
```

---

# 十四、research_runs

记录每次 Agent 运行。

例如：

```text
id

started_at
finished_at

status

queries_generated

candidates_found

articles_fetched

articles_analyzed

articles_saved

duplicates_skipped

errors

duration_seconds
```

---

# 十五、search_queries

记录 Agent 搜过什么。

字段：

```text
id

research_run_id

query

language

provider

results_count

created_at
```

这样可以分析：

```text
Agent 最近搜过什么？
```

避免每天大量重复搜索。

---

# 十六、去重

必须同时使用：

```text
URL
```

和：

```text
SHA256 content hash
```

处理重复。

还需要避免重复候选：

```text
canonical URL
normalized URL
```

移除：

```text
utm_source
utm_medium
utm_campaign
```

等 Tracking 参数。

---

# 十七、Scheduler

系统必须能够自动运行。

使用简单方案。

V1 推荐：

```text
APScheduler
```

不要引入：

```text
Celery
Redis
```

默认：

```text
每 6 小时执行一次
```

必须可以通过 `.env` 设置：

```env
AGENT_ENABLED=true
AGENT_INTERVAL_HOURS=6
```

---

# 十八、同时支持手工命令启动 Agent

虽然前台不需要输入 URL，但是开发调试时必须可以手工运行 Agent。

例如：

```bash
python scripts/run_agent.py
```

执行一次完整 Research Run。

用于开发和测试。

---

# 十九、Agent 启动时行为

FastAPI 启动后：

如果：

```env
AGENT_ENABLED=true
```

启动 Scheduler。

但是不要启动多个重复 Scheduler。

开发环境 `--reload` 时必须特别注意避免重复 Job。

如果实现起来不够可靠：

可以将 Scheduler 放成独立 Python Process。

优先保证可靠性。

---

# 二十、系统必须保存运行状态

前台应该知道：

```text
Agent Running
Idle
Error
Disabled
```

还应该显示：

```text
Last Run
Next Run
Articles Found
Articles Saved
Errors
```

---

# 二十一、FastAPI

实现：

```text
GET /api/health
```

---

实现：

```text
GET /api/llm/status
```

---

实现：

```text
GET /api/agent/status
```

例如：

```json
{
  "status": "idle",
  "enabled": true,
  "last_run": "...",
  "next_run": "...",
  "current_model": "..."
}
```

---

实现：

```text
POST /api/agent/run
```

这个不是导入 URL。

而是：

> 立即执行一次完整自动研究任务。

前台可以提供：

```text
Run Research Now
```

按钮。

---

实现：

```text
GET /api/research-runs
```

查看 Agent 历史执行记录。

---

实现：

```text
GET /api/research-runs/{id}
```

查看某次 Research Run。

---

实现：

```text
GET /api/articles
```

支持：

```text
keyword
category
min_solo_score
min_opportunity_score
source
date_from
date_to
page
page_size
sort
```

---

实现：

```text
GET /api/articles/{id}
```

---

实现：

```text
GET /api/stats
```

---

# 二十二、不要实现 URL 输入页面

再次强调：

删除：

```text
Import URL
Analyze URL
Manual URL Input
```

网站的角色不是“告诉 AI 去哪里”。

网站的角色是：

> 查看 AI 自己发现了什么。

---

# 二十三、前台

使用：

```text
Vue 3
TypeScript
Vite
Vue Router
Pinia
```

前台页面：

```text
Dashboard
Articles
Opportunities
Research Runs
Agent Status
Settings
```

---

# 二十四、Dashboard

显示：

```text
Agent Status

Last Research Run

Next Research Run

Today's New Articles

Total Articles

High Opportunity

Solo-Friendly Opportunities
```

同时显示：

```text
Latest Findings
```

和：

```text
Top Opportunities
```

---

# 二十五、Agent Status

建立：

```text
/agent
```

显示：

```text
Local LLM
Connected / Disconnected

Model
Qwen...

Agent
Running / Idle / Error

Scheduler
Enabled / Disabled

Last Run

Next Run
```

同时提供：

```text
Run Research Now
```

按钮。

按钮调用：

```text
POST /api/agent/run
```

---

# 二十六、Research Runs 页面

建立：

```text
/research-runs
```

显示：

```text
Run Time
Duration
Queries
Candidates
Fetched
Analyzed
Saved
Duplicates
Errors
Status
```

点击可以查看：

```text
Agent 搜了哪些 Query
从哪些来源找到结果
哪些文章最终保存
```

---

# 二十七、Articles

显示 AI 已经自动收集的文章。

字段：

```text
Title
Source
Category
Company
Revenue
Solo Score
Opportunity Score
Collected At
```

---

# 二十八、Opportunities

默认：

```text
relevant = true
opportunity_score >= 7
```

按照：

```text
Opportunity Score DESC
```

显示。

重点突出：

```text
为什么值得关注
商业模式
收入
获客方式
Solo Developer Score
```

---

# 二十九、文章详情

显示：

```text
AI Summary

Company

Founder

Product

Business Model

Target Customer

Pricing

Revenue

Technology

Customer Acquisition

Key Insights

Solo Developer Score

Opportunity Score

Confidence Score

Analysis Reason

Discovery Query

Original Source

Original Article
```

---

# 三十、Agent Research Goals

建立配置：

```text
config/research_goals.yaml
```

例如：

```yaml
topics:

  - solo founder
  - one-person company
  - AI SaaS
  - AI startup
  - AI agent
  - micro SaaS
  - indie hacker
  - bootstrapped startup
  - AI developer tools

focus:

  - revenue
  - MRR
  - ARR
  - pricing
  - customer acquisition
  - product-market fit
  - low startup cost
  - solo developer feasibility

languages:

  - en
  - zh
  - ja
```

Agent 每次运行参考这些目标。

---

# 三十一、限制本地机器资源

这是 MacBook Air M3 16GB。

必须注意：

```text
不要高并发调用 LLM
```

默认：

```text
LLM concurrency = 1
```

网页 HTTP 请求可以有少量并发。

例如：

```text
3～5
```

但是 LLM 分析默认串行。

---

# 三十二、文章长度限制

不要直接把极长文章全部发送给 Qwen。

设置：

```text
MAX_ARTICLE_CHARS
```

例如：

```text
30000
```

必要时进行合理截断。

优先保存：

```text
标题
开头
主要正文
结尾
```

未来再加入 chunking。

V1 不要做复杂 RAG。

---

# 三十三、运行失败不能中断整个批次

例如：

```text
20 篇文章
```

第 7 篇失败。

必须：

```text
记录错误
继续第 8 篇
```

最终 Research Run：

```text
18 success
2 failed
```

不能整个任务失败。

---

# 三十四、前台 Settings

只读显示：

```text
Database

LM Studio URL

Current Model

Agent Interval

Search Provider

RSS Feeds

Max Articles Per Run
```

V1 不需要从浏览器修改配置文件。

---

# 三十五、README

README 要写清楚完整启动方法。

例如：

## Terminal 1

启动 LM Studio：

```text
Load Qwen3 8B MLX 4-bit
Start Local Server
```

## Terminal 2

Backend：

```bash
cd backend

source .venv/bin/activate

uvicorn app.main:app --reload
```

## Terminal 3

Frontend：

```bash
cd frontend

npm run dev
```

然后：

```text
http://localhost:5173
```

---

# 三十六、调试 Agent

手工：

```bash
cd backend

python scripts/run_agent.py
```

输出：

```text
Research run started

Generating queries...

10 queries generated

Collecting RSS...

Collecting Hacker News...

Searching web...

42 candidates found

Removing duplicates...

31 candidates remaining

AI ranking...

12 selected

Fetching articles...

Analyzing...

8 articles saved

Research run completed
```

---

# 三十七、日志

输出清晰日志：

```text
[Agent]

[Search]

[Fetch]

[LLM]

[Database]
```

例如：

```text
INFO [Agent] Research run started

INFO [Search] Query: solo founder AI SaaS revenue

INFO [Search] Found 12 results

INFO [Fetch] Fetching ...

INFO [LLM] Candidate score: 8

INFO [Database] Article saved
```

---

# 三十八、Codex 必须实际测试

开发完成以后：

运行：

```bash
python -m compileall .
```

运行：

```bash
pytest
```

运行：

```bash
python scripts/run_agent.py
```

如果当前无法访问 Search API：

至少验证：

```text
RSS
Hacker News
mock search provider
```

然后：

```bash
npm run build
```

有 lint：

```bash
npm run lint
```

发现问题自己修复。

---

# 三十九、核心验收场景

项目完成后，我应该能够：

```text
1.
启动 LM Studio

2.
启动 Qwen3

3.
启动 Backend

4.
启动 Frontend

5.
什么 URL 都不输入

6.
Agent 自动启动

7.
Agent 自动生成搜索关键词

8.
自动读取 RSS / Hacker News / Search API

9.
自动找到候选文章

10.
自动筛选

11.
自动访问网页

12.
自动调用本地 Qwen

13.
自动分析

14.
自动保存 SQLite

15.
打开网站

16.
直接看到 AI 已经替我发现的创业机会
```

---

# 四十、最终目标

系统应该逐渐成为：

> 一个每天自动替我研究互联网的 AI 创业研究员。

而不是：

> 一个需要我不断给它文章 URL 的网页总结工具。

Agent 应该主动工作：

```text
发现
↓
搜索
↓
阅读
↓
筛选
↓
分析
↓
积累
↓
比较
↓
寻找机会
```

---

# 四十一、V1 暂时不做

暂时不要实现：

```text
RAG

Embedding

Vector Database

LangGraph

多 Agent

云端 GPT

用户系统

付费系统

云部署
```

先把：

```text
本地自动研究 Agent
+
本地数据库
+
前台情报网站
```

完整做通。

---

# 四十二、现在开始开发

请：

```text
检查当前目录
↓
创建项目结构
↓
开发本地 LLM Client
↓
开发 RSS Collector
↓
开发 Hacker News Collector
↓
开发 Search Provider 抽象
↓
开发 Query Planner
↓
开发 Research Agent
↓
开发 SQLite
↓
开发 FastAPI
↓
开发 Vue 前台
↓
开发 Scheduler
↓
运行 Agent
↓
运行测试
↓
修复错误
```

不要只给我代码建议。

直接：

```text
创建文件
执行命令
运行
验证
修复
```

直到完成一个可以实际运行的 AIStartupRadar V1。
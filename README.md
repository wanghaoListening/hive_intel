# Hive Intel

跨境电商选品分析平台，面向 Ozon、Wildberries、Yandex Market 卖家，整合多平台商品数据与俄罗斯本土需求信号（Yandex 搜索、VK、Reddit），提供 REST API 与对话式选品助手。

## 功能

- **多平台采集**：Ozon / WB / Yandex Market 商品数据
- **需求侧信号**：Yandex Wordstat、VK 社媒、Reddit 俄区
- **趋势评分**：规则引擎 + LightGBM 预测（可扩展）
- **选品推荐**：按平台、类目、预算推荐 Top-N
- **对话助手**：自然语言查询爆款与趋势（`/api/v1/chat`）
- **定时任务**：APScheduler 自动采集与评分

## 快速开始

### 1. 启动依赖

```bash
docker compose up -d
```

### 2. 安装依赖

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### 3. 配置环境

```bash
cp .env.example .env
```

### 4. 数据库迁移

```bash
alembic upgrade head
python scripts/seed_data.py
```

### 5. 启动服务

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

访问 API 文档：http://localhost:8000/docs

## API 示例

```bash
# 健康检查
curl http://localhost:8000/health

# Ozon 选品推荐
curl -X POST http://localhost:8000/api/v1/recommendations \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-api-key" \
  -d '{"target_platform": "ozon", "top_n": 5}'

# Yandex 关键词趋势
curl "http://localhost:8000/api/v1/trends/keywords" \
  -H "X-API-Key: dev-api-key"

# 对话式查询
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-api-key" \
  -d '{"message": "Ozon 最近什么最火？", "stream": false}'

# 手动触发采集
curl -X POST http://localhost:8000/api/v1/jobs/trigger/sync_ozon_products \
  -H "X-API-Key: dev-api-key"
```

## 项目结构

```
app/
├── api/v1/          # REST API 路由
├── chat/            # 对话式选品助手
├── collectors/      # 各平台数据采集
├── pipelines/       # ETL 入库
├── analytics/       # 趋势评分与预测
├── services/        # 业务逻辑
├── models/          # SQLAlchemy ORM
└── jobs/            # 定时任务
```

## 开发

```bash
ruff check app tests
pytest
```

## 环境变量

见 [.env.example](.env.example)。关键配置：

| 变量 | 说明 |
|------|------|
| `DATABASE_URL` | PostgreSQL 连接 |
| `REDIS_URL` | Redis 连接 |
| `LLM_API_KEY` | 对话助手 LLM（可选，未配置时使用规则 fallback） |
| `VK_ACCESS_TOKEN` | VK API |
| `YANDEX_WORDSTAT_TOKEN` | Yandex Wordstat |

## License

MIT

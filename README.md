# Zentao Service

`Zentao Service` 是一个基于 `FastAPI` 的后端适配服务。提供项目、执行、需求、缺陷、测试单和测试用例查询，以及测试用例批量创建和同名更新能力。

## 已提供 API

- `GET /api/v1/health/live`
- `GET /api/v1/health/ready`
- `GET /api/v1/zentao/projects`
- `GET /api/v1/zentao/projects/{project_id}`
- `GET /api/v1/zentao/projects/{project_id}/executions`
- `GET /api/v1/zentao/executions/{execution_id}`
- `GET /api/v1/zentao/executions/{execution_id}/stories`
- `GET /api/v1/zentao/executions/{execution_id}/bugs`
- `GET /api/v1/zentao/executions/{execution_id}/cases`
- `POST /api/v1/zentao/testcases`
- `GET /api/v1/zentao/executions/{execution_id}/testtasks`
- `GET /api/v1/zentao/testtasks/{testtask_id}`

业务接口都必须传 `Authorization: Bearer <token>`，并且必须在 query 中显式传 `base_url`。分页列表接口只支持 `base_url`、`page`、`page_size`；需求列表、详情与创建接口只支持 `base_url`。

`POST /api/v1/zentao/testcases` 会先检查对应 `execution` 下是否已有同名用例，命中则自动改为更新，不再重复创建。

批量创建测试用例请求示例：

```json
{
  "productID": 1,
  "project": 2,
  "execution": 3,
  "cases": [
    {
      "title": "测试压敏模块显示是否正常",
      "module": 0,
      "story": 0,
      "pri": 3,
      "precondition": "已进入压敏模块页面",
      "steps": ["步骤1", "步骤2"],
      "expects": ["期望1", "期望2"]
    }
  ]
}
```

## 配置

项目统一使用 `config/zentao.toml`。首次启动前复制示例配置并按需调整：

```bash
cp config/zentao.example.toml config/zentao.toml
```

```toml
[service]
app_name = "zentao-service"
app_env = "local"
api_v1_prefix = "/api/v1"
host = "127.0.0.1"
port = 8010
enable_docs = true
log_level = "INFO"
log_json = false

[zentao]
base_url = "https://your-zentao-host"
timeout_seconds = 15
verify_ssl = true
ca_file = ""
```

`base_url` 会按请求里的 `base_url` 覆盖配置文件值；配置文件中的 `timeout_seconds`、`verify_ssl`、`ca_file` 会继续复用。项目不再保存账号密码，也不提供登录换 token 能力。

## 统一响应

成功响应：

```json
{
  "code": 0,
  "message": "ok",
  "data": {}
}
```

失败响应：

```json
{
  "code": 50000,
  "message": "Internal server error.",
  "data": {},
  "errors": null
}
```

## 常用命令

安装依赖：

```bash
uv sync
```

启动服务：

```bash
uv run python main.py
```

运行测试（测试使用仓库内的示例配置，不依赖本地 `config/zentao.toml`）：

```bash
uv run pytest
```

运行检查：

```bash
uv run ruff check .
uv run ruff format --check .
```

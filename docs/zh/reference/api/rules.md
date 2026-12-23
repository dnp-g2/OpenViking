---
description: 编译与检索上下文规则（Beta）的 HTTP API 参考。
status: beta
---

# 规则 API（Beta）

本页提供将强约束编译为持久 Rule 及按任务上下文召回适用 active 规则的 HTTP 与 Python HTTP SDK 契约。[CLI](../cli/ov.md#ov-compile) 支持规则编译，TypeScript 与 Go SDK 暂无专用规则方法。所有操作作用于当前认证用户的规则库 `viking://user/<user_id>/memories/rules/`，遵循[标准响应格式](overview.md)。

## 端点总览

| 方法 | 路径 | 状态码 | 用途 |
|---|---|---|---|
| `POST` | `/api/v1/compile` | `202 Accepted` | 提交规则指令或文本来源进行后台编译 |
| `POST` | `/api/v1/rules/search` | `200 OK` | 按任务上下文召回适用的 active 规则 |

## 规则接口

### 编译规则

`POST /api/v1/compile` · 权限：`USER / ADMIN`

提交异步规则编译任务（`202 Accepted`），从指令或来源材料中提炼强约束并在当前用户的 `active` 与 `paused` 规则集合上规划变更。需要可用的 Compiler 模型（默认复用服务端 VLM，可通过 `rules.compiler` 覆盖）；普通会话提交不会触发编译。

将 `to` 设为当前用户的规则根目录（`viking://~/memories/rules` 或 `viking://user/<user_id>/memories/rules`），不传 `skill`、`args` 和 `compile_name`。每次受理都会创建独立任务。携带 `Idempotency-Key` 时返回 HTTP 400（`INVALID_ARGUMENT`），不创建任务。

**请求参数**

| 参数 | 位置 | 类型 | 必填 | 默认值 | 说明 |
|---|---|---|---|---|---|
| `to` | Body | string | 是 | — | 当前用户的规则根目录 `viking://~/memories/rules` |
| `instruction` | Body | `string \| null` | 条件必填 | `null` | 规则正文或明确变更指令（≤ 64,000 字符；无 `from` 时去空白后不可为空） |
| `from` | Body | `array` | 条件必填 | `[]` | 最多 16 个可解析文本来源（与 `instruction` 至少提供一项；扩展名为图片、音频或视频的 `path`、`source_name` 或临时文件会使任务失败；Rule 来源读取器会跳过其读到的二进制文件并列入 `source_limits.binary`（新来源会先导入，导入过程可能单独处理媒体；`fail` 阻止之后的 Rule 编译器调用）；Python SDK 支持在 `options["sources"]` 传入 `viking://`、URL 或本地路径字符串） |
| `on_source_limit` | Body | `"warn" \| "fail" \| null` | 否 | 服务端设置 | 覆盖本次编译的 `rules.on_source_limit`。仅规则编译接受此字段，其他 Compile 请求返回 HTTP 400。Python SDK 使用 `options={"on_source_limit": "fail"}` |

`warn` 使用可用文本继续编译，并报告触发的限制。触发限制时，`fail` 会在召回规则、调用模型或写入规则之前停止。服务端在收集来源后检查限制，因此此时可能已经导入新来源。服务端在 `ov.conf` 中的 `rules.on_source_limit` 默认为 `warn`。

编译器按批次把来源文本发送给模型。每个批次被采纳的计划最多包含 64 个操作；超过此数的回答会交回模型修复，因此一个批次可能对应多次回答。默认情况下，批次大小由模型上下文窗口决定。服务端设置 `rules.compiler_batch_tokens`（默认 `0`，否则至少为 `256`）为单个批次的指令与来源文本设置较小的目标 token 数。取值大于 `0` 时，编译器只在 Markdown 标题处切分来源文本；对于超过目标大小的章节，再在空行处切分。表格（连同其单行标题）和围栏代码块保持完整，最大不超过上下文窗口允许的大小。超过目标大小且没有空行的普通文本，会在能容纳的最近换行或句末处切分。只有指令、没有来源的请求仍使用默认批次。

HTTP `from[]` 每项采用以下三种形式之一：
- 已有资源：`"viking://resources/standards"` 或 `{"resource_uri": "viking://resources/standards"}`
- 新远程来源：`{"path": "https://example.com/standards.md"}`（字段见[资源与 Watch API](resources.md)）
- 新本地来源：`{"temp_file_id": "upload-id", "source_name": "standards.md"}`（先调用 `POST /api/v1/resources/temp_upload` 上传，目录须先打包为 ZIP）

编译器规划的变更操作（无按 ID 直接修改或恢复 archived 规则的公开接口）：`NEW`、`UPDATE`、`REPLACE`（归档旧规则）、`NOOP`、`UNCERTAIN`/`REJECT`、`PAUSE`、`RESTORE` 与 `ARCHIVE`（须在 `instruction` 中明确授权）。

**请求示例**

```bash
curl -X POST http://localhost:1933/api/v1/compile \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-key" \
  -d '{"to":"viking://~/memories/rules","instruction":"仓库声明开源时，必须提供完整的项目许可证文本。"}'
```

**返回示例**（`202 Accepted`）

```json
{
  "status": "ok",
  "result": {
    "task_id": "rule_compile_example",
    "task_type": "rule_compile",
    "status": "pending",
    "resource_id": "viking://user/alice/memories/rules",
    "stage": "queued",
    "result": null,
    "error": null
  }
}
```

轮询 `GET /api/v1/tasks/{task_id}`（见[系统与任务 API](system-and-ops.md)）直至 `result.status` 变为 `"completed"`（并处理 `"failed"`/`"cancelled"`），若存在 `write_result.task_id` 须待其索引完成后再搜索：

```json
{
  "status": "ok",
  "result": {
    "task_id": "rule_compile_example",
    "task_type": "rule_compile",
    "status": "completed",
    "result": {
      "rules_root": "viking://user/alice/memories/rules",
      "source_uris": [],
      "plan_reason": "创建项目许可证要求。",
      "batch_count": 1,
      "operations": [
        {
          "operation": "NEW",
          "atomic_id": "project-license",
          "uri": "viking://user/alice/memories/rules/repository-license/project-license.md"
        }
      ],
      "written_uris": [
        "viking://user/alice/memories/rules/repository-license/abstract.md",
        "viking://user/alice/memories/rules/repository-license/project-license.md"
      ],
      "write_result": {"task_id": "write_example"}
    },
    "error": null
  }
}
```

**返回字段说明**：初始返回后台任务记录（`task_id`、`task_type`、`status`、`resource_id`、`stage`）。完成后的 `task.result` 包含 `rules_root`、`source_uris`、`plan_reason`、`batch_count`、`batches[]`、`operations[]`、`written_uris[]`、`write_result`、`source_limits` 与 `corrections`。Rule 只接受与输入完全一致的引文。`corrections` 记录每次编译器调用（`model_calls`；`attempts[]` 含 `batch`、`attempt`、`mode`、`seconds`、`response_chars`、`problems[]`（含 `index`/`rule`/`kind`），完整计划回答还含 `raw_mutations`（回答中的操作数，无法计数时为 `null`），未返回答案的调用还含 `error_type`）以及每次应用的引文纠正（`corrected_quotes[]` 含 `batch`、`attempt`、`index`、`rule`、`field`、`original`、`used`）。`mode` 为 `full` 表示请求完整计划，为 `quotes` 表示仅请求纠正引文。`batches[]` 每个批次一项：`batch`、`source_tokens`（估算值）、`first_heading`（批次中第一个 Markdown 标题，没有标题时为 `null`）、`operations`（采纳计划中的操作数）、`max_answer_operations`（该批次任一完整计划回答中的最大操作数，无法计数时为 `null`）、`saturated`（当 `max_answer_operations` 为 `null` 或不少于 64，或批次说明包含 `NOT COVERED:` 时为 `true`，表示该批次可能遗漏了要求）、`protected_block_cut`（表格或代码块超过上下文窗口允许的大小而被切分时为 `true`；使用默认批次时为 `null`，因为默认批次不识别表格和代码块）、`seconds` 与 `reason`。编译失败时，`task.result` 也包含 `source_limits` 与 `corrections`。常见错误：`400 INVALID_ARGUMENT`（缺少输入、超长文本、未知字段）。来源检查在返回 `202` 之后的后台任务中进行：媒体来源，以及跳过二进制文件后没有可读文本的来源，会使任务失败。后台失败记录在 `task.error`，错误码为 `RULE_COMPILE_FAILED`。

`task.result.source_limits` 包含以下字段：

| 字段 | 类型 | 说明 |
|---|---|---|
| `limited` | boolean | `cut`、`skipped`、`directories` 或 `unreadable` 任一非空时为 `true`。`binary` 不影响此字段。仅提供指令时，所有列表均为空 |
| `cut` | array | 每个被截断的文件对应一个 `{uri, kept_chars, total_chars}` 对象 |
| `skipped` | array | 字符预算用完后跳过的来源或文件 URI |
| `directories` | array | 每个达到列出上限的目录对应一个 `{uri, limit}` 对象 |
| `unreadable` | array | 字符预算用完后读取失败的目录条目 URI，以及 URI 中含 `#` 或 `?` 且因扩展名被拒绝读取的文件 |
| `binary` | array | 读取器读到并作为二进制文件跳过的文件 URI（上述列出上限与预算限制仍然适用）：已知二进制扩展名（图片、音频、视频、PDF、Office、压缩包），或文本中包含 NUL 字符（包括含 ASCII 字母的 UTF-16 和 UTF-32 文本）。仅用于报告，不影响 `limited`。URI 中含 `#` 或 `?` 且因扩展名被拒绝读取的文件改列入 `unreadable`，因为扩展名检查会在 `#` 和 `?` 处截断 URI（T2-13） |

来源文本的预算为 128,000 字符。每个文件的计数包含生成的来源标题。截断目录文本时，连接文件片段的空行不计入该目录的字符预算。合并后的目录文本（含这些空行）会占用后续来源的预算。顶层来源之间的空行不计入预算。每个目录来源最多列出 128 个条目，包括子目录。

**SDK**：Python `client.rule_compile(instruction=..., options={"sources": ...})` · TypeScript 暂不支持 · Go 暂不支持

### 检索适用规则

`POST /api/v1/rules/search` · 权限：`USER / ADMIN`

先语义召回 Scenario 并过滤无关场景，再返回命中的 active Rule 完整正文（`200 OK`）。须待编译及索引任务完成后以同一用户身份查询；公开接口不提供 `limit`、`scenario_limit` 或 `target_uri`。

**请求参数**

| 参数 | 位置 | 类型 | 必填 | 默认值 | 说明 |
|---|---|---|---|---|---|
| `task_context` | Body | `string` | 是 | — | 非空任务目标、对象、计划动作与已知事实（≤ 64,000 字符） |
| `rule_probability_threshold` | Body | `number` | 否 | `0.65` | 闭区间 `[0, 1]` 命中阈值（Python SDK 传在 `options`） |

**请求示例**

```bash
curl -X POST http://localhost:1933/api/v1/rules/search \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-key" \
  -d '{"task_context":"核查仓库许可证：README 声明开源，下一步检查 LICENSE 正文。","rule_probability_threshold":0.65}'
```

**返回示例**

```json
{
  "status": "ok",
  "result": {
    "rules": [],
    "scenarios": [],
    "rendered": "# Applicable OpenViking Rules\n...\nMatched 0 active Rule(s).",
    "scenario_selection": null,
    "delivery": {"complete": true, "rule_count": 0, "rendered_chars": 730}
  }
}
```

**返回字段说明**：`rules[]`（`atomic_id`、`revision`、`scenario_id`、`probability`、`uri` 及完整存储 Markdown `content`）、`scenarios[]`（进入规则加载阶段的 Scenario ID 列表）、`rendered`（供 Agent 使用的应用步骤与完整规则块，零命中时仍返回）、`delivery`（`complete`、`rule_count`、`rendered_chars`；`complete: true` 仅表示未截断，不代表全库召回）、`scenario_selection`（`object | null`），以及可选 `judge`（`"jev_noul"` 或 `"pass"`）与 `warning`（Jev 未配置或失败时放行候选并返回 `probability: 1.0` 与 `warning`）。空结果不构成合规结论；请显式处理读取或请求错误，切勿视作无规则。常见错误：`400 INVALID_ARGUMENT`（空白或超长文本、阈值越界、多余字段）。
**SDK**：Python `client.rule_search(task_context, options={"rule_probability_threshold": ...})` · TypeScript 暂不支持 · Go 暂不支持

## 相关文档

- [规则指南（Beta）](../../features/rules.md)
- [系统状态、任务与可观测 API](system-and-ops.md)
- [服务端配置](../config/server.md)
- [HTTP API 与 SDK 约定](overview.md)

# Codex 实测

同任务、同模型及推理强度、同权限、同初始文件。分别用普通流程和显式调用 Skill 的流程，在独立会话执行。交替次序，保留全部试次和验收结果。样本有限时报告实测范围，避免把最佳一次推广到其他任务。

从 `codex exec --json` 的单个 `turn.completed.usage` 读取该任务的用量。如交付需要多轮，应累加该任务的各个独立 turn，避免重复读取累计计数。公开展示仅导出数字与受审查的合成例子。

| 字段 | 用法 |
|---|---|
| `input_tokens` | 计入输入，包括其中的缓存输入 |
| `cached_input_tokens` | 上述输入的子集。输入减缓存输入可报告非缓存输入 |
| `output_tokens` | 输出总量 |
| `reasoning_output_tokens` | 仅在运行时明确报告时单列。若已包含在输出里，避免再加 |
| 总 Token | 输入加输出。含 Skill 的正常加载开销 |
| 上下文窗口 | 当下能保留的上下文容量，区别于累计用量 |
| API 成本与订阅额度 | 分开核对对应计费和产品使用规则。Token 本身无法替代账单或订阅额度数据 |

同时对比耗时、可观察工具调用、测试及结果。工具事件中能够识别出的读取命令数量是近似值，区别于读取文件总数。条件不明时标记不可测，字符数与实际模型用量分开写。

[Codex CLI 非交互模式](https://learn.chatgpt.com/docs/non-interactive-mode) · [Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching)

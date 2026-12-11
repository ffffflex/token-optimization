# Token Optimization

[English](README.md)

免费的 Codex Skill。遇到长日志、反复读文件或上下文太长时，先找出无效消耗，再用必要的代码和证据把任务做完。

## 安装

把这段指令发给 Codex：

```text
$skill-installer
从 https://github.com/ffffflex/token-optimization/tree/v0.1.0/skills/token-optimization 安装这个 Skill，并验证新会话能发现它。
```

macOS/Linux 也可直接运行 Codex 安装器：

```sh
python3 ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --repo ffffflex/token-optimization --path skills/token-optimization \
  --ref v0.1.0 --dest "$HOME/.agents/skills" --method download
```

[下载 v0.1.0 安装包及 SHA-256](https://github.com/ffffflex/token-optimization/releases/tag/v0.1.0)。
安装后开新会话，再发送：

```text
$token-optimization
检查当前任务的上下文和 Token 消耗。减少重复文件读取、冗余日志和无效工具调用，保留必要的安全证据和验收步骤。
```

## 能做什么

- 诊断常驻说明、历史对话、工具结果与重复操作带来的用量。
- 先搜索，再读取关联代码和必要上下文。
- 保留长日志和退出码，按需显示断言、失败堆栈和摘要。
- 保存长任务的关键决策、验证结果与待办。
- 辨别缓存输入、总 Token、上下文窗口、API 成本和订阅额度。

## 三类任务对照

查看 [实际试次、用量和通过率](benchmarks/RESULTS.md)。
同一模型、同一推理强度，对代码定位、Bug 修复和测试日志分析分别进行普通流程与 Skill 流程对照。
真实用量来自 Codex CLI，包含 Skill 的加载开销。缓存输入已包含在输入中。
Skill 无需第三方运行依赖。复测需要 Python 3 和已登录的 Codex CLI。

实际耗用会随任务变化。短任务也可能变贵，缓存命中也会变化。Skill 提供任务内工作方法和实测流程，无后台服务，不控制 Codex 订阅用量。

## 来源与许可证

Based on bm629/agent-skills.

Chinese localization and Codex adaptation by FlexStudio.

[具体上游版本及改动](UPSTREAM.md) · [MIT 许可证](LICENSE)

# Codex 执行入口

从本 Skill 目录运行。Python 3.10+，逻辑地图额外依赖 SymPy。使用独立虚拟环境，记录实际 Python 与依赖版本。WORK 替换为仓库外的私人绝对路径。

```sh
python -m pip install -r requirements-logic.txt
python scripts/project.py init WORK --plan logic-map
python scripts/project.py status WORK
python -B -m unittest discover -s scripts -v
python scripts/logic_map.py examples/firm.json WORK/runs/fixture-001 --mode fixture
python scripts/logic_map.py examples/blind.json WORK/runs/queue-001 --mode queue
```

已有项目先 status。不要覆盖旧方案或快照。把旧版本与新计划逐项比较，在 DECISIONS.md 登记已见结果、改动和原因，另存旧稿再更新工作副本。只在计划、材料和预算明确后运行 python scripts/project.py lock WORK。保留所有运行对应的方案摘要、输入和代码版本。已运行的离线演示标记为已知测试。校验 academic_records.py 的工作 ID，沿用原项目。

## 检查输出

读取 runs/fixture-001/map.json。variables 是变量词典，config.operators 和脚本的算子约束组成语法，relations 的每行依次为输出、左输入、运算符、右输入，corpus 记录候选及判定。half_sum 和 half_diff 表示和或差的一半。states 的 recovery 给出按顺序执行的 relations 零基索引，transitions 使用 states 零基索引。正向推导从 seed 按 relations 作闭包。状态枚举覆盖非空且大小不超过初始集合的集合。enumeration_complete 只指已生成关系库内的这个范围。stop 是生成阶段的停止原因。

queue 模式不联网，将第一轮新含义的请求存入 corpus 中的 payload，全部标为未决。后续层依赖实际判断。

复核 Q,p,c → Q,p,u → Q,p,m 两次换元。用独立数值程序核对反向路径，并检查少一个变量时何处失败。fixture 内含硬编码答案，只测工程正确性。真实数据的注册恒等式要先核对来源和逐行误差，脚本假定它们成立。

## AI 语义初筛

examples/blind.json 为脱敏格式示例。每份配置一个统一口径。variables 中按定义、单位指数、定义域排列。定义域可用 positive、nonzero、real。identities 为按依赖排序的已知派生式，盲测相应目标时清空。脚本只枚举不同变量的二元四则表达式。扩展算子、跨期处理、AI 提案、人工裁决后的正式图与训练属于后续研究任务。

先核查数据授权、费用和服务兼容性。配置环境变量 LOGIC_API_URL（完整 HTTPS chat/completions 地址）、LOGIC_MODEL（尽量固定模型版本）、LOGIC_API_KEY（仅用本地密钥管理）。只发送允许外发的定义、单位、上下文和公式。不要在聊天、代码或日志中粘贴密钥。没有获准配置时继续离线研究，保存待审清单，不伪造实测。

```sh
python scripts/logic_map.py examples/blind.json WORK/runs/blind-001 --mode api
```

budget 是枚举候选上限，也是单次运行 API 请求数的上界。先小预算试跑，另行约束总费用。模型需按提示返回纯 JSON。调用错误、非 JSON 或缺字段时停止本次构图，记录失败并检查服务。保留缓存后用完全相同命令恢复。已生成 map.json 时用新目录。严禁在不同评估组间共享缓存。缓存按提示、服务、模型及语义输入隔离。API 输出均属临时探索，记录模型与提示版本、时间、实际调用次数、成本和审核人。先检查每条关系的条件、拒绝原因和错误传播，再独立重建正式图。

## 第一轮交接

输出旧研究清单、待核查的定义、三法则证明与反例、一次完整递归轨迹、盲测设计和执行状态。之后按锁定计划推进 E1 到 E7。每步更新 STATUS.md、DECISIONS.md 和 EVIDENCE.md。证据不足时指出哪一步需要哪份材料，同时继续其他可执行任务。最终提交研究发现，不自动写论文。

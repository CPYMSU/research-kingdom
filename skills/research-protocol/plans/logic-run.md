# 制造业研究执行指南 | 仅供协调者使用

在研究仓库的 skills/research-protocol 目录运行。Python 3.10+，建议使用单独虚拟环境。WORK 表示私人绝对路径，不能直接使用字面量。所有包含研究问题的材料只在受控工作空间内使用。正式盲测只允许以下入口，文末工程例子不能替代。

## 初始化和登记

```sh
python -m pip install -r requirements-logic.txt
python -B -m unittest discover -s scripts -v
python scripts/project.py init WORK --plan logic-map
python scripts/project.py status WORK
```

已有研究先 status，核对旧快照，禁止覆盖原件。新版本可用新的私人目录接续，复制历史材料并记录旧工作 ID、旧锁和已知答案。在主 Skill 的 academic_records.py 初始化或复用同一工作 ID。归档实际代码提交号、依赖、源数据哈希和输入映射。

阅读 PROTOCOL.md。按附录填写 SOURCES.md、KEY.md、SPLITS.md、ENDPOINTS.md 和 DESIGN.json。按实际字段调整两个组。示例是预算上限建议，并非已授权额度。为对应记录填入实质内容。未完成预设时继续数据核对和工程测试，不得删除 TODO 冒充完成。锁定后不得向 SOURCES.md 追加运行日志，使用 EVIDENCE.md。

```sh
python scripts/project.py lock WORK
python scripts/blind_study.py prepare WORK
python scripts/blind_study.py verify WORK
python scripts/blind_study.py queue WORK --arm A
python scripts/blind_study.py queue WORK --arm B
```

将 prepare 返回的 SHA-256 存入独立只读记录，后续 verify 与原摘要人工核对。queue 只生成第一轮未决请求。检查 pending.json 中的字段和口径，确认不含隐藏答案、研究提示、文件路径或观测值。核对失败另开版本，禁止手改 packet.json。脚本在保管人本机运行。发现模型是外部无记忆接口，不是在本目录读文件的 Codex。确保服务端未附加工具、跨请求历史或检索，且接受标准 chat/completions 消息。禁止复用已暴露的会话。

## 获准的真实语义请求

先按授权在本地配置 LOGIC_API_URL、LOGIC_MODEL 和 LOGIC_API_KEY，核对服务方数据权限、固定模型版本、运行预算与用量上限。若无法满足，只保留队列，不执行下列在线命令。默认两臂的候选预算合计 840，实际调用受去重和语义接受率影响。先用无关样例测算费用，不将同一数据的试验当作未见结果。

```sh
python scripts/blind_study.py run WORK --arm A --live
python scripts/blind_study.py run WORK --arm B --live
```

分别归档 blind/A 和 blind/B。等待两组完成再分析任何结果。每轮从批准字段建立表达式，模型只看无状态的逐条判断请求和本组必要父定义。预设公式库为空。缓存只用于同一组中断恢复。出现异常记录请求、状态及已消耗预算，无需复制密钥。中断后保留目录，以相同命令恢复。完整运行计入重试开销，禁止无上限重试。没有 API 或真实评阅时，继续独立数据整理、证明、合成算例和留出前的程序验证。

## 分阶段揭盲

冻结前完成专家或明确标为暂定的独立评阅。将可核查候选清单和裁决填入 SELECTION.md、ADJUDICATION.md，包含外部证据文件摘要。执行下列第一条命令。保管人核验记录、签存摘要后才可对照 KEY.md 和评估主库留出段。完成 N_RESULTS.md 与 TRANSFER.md 后再执行第二条，通过后才打开 BLS 结果。

```sh
python scripts/blind_study.py candidates WORK
python scripts/blind_study.py external WORK
```

重复命令核对阶段摘要。脚本检查冻结文件与阶段先后，真实数据访问权由保管人隔离。不得用脚本成功替代语义复核、真实访问审计或经济学验证。任何方向均可接受。最终提交可复现研究报告，暂不写论文。

## 工程自测与输出解读

以下命令只在另一份测试目录中执行，与双盲样本分开。替换 TEST 为该目录。

```sh
python scripts/logic_map.py examples/firm.json TEST/runs/fixture-001 --mode fixture
python scripts/logic_map.py examples/blind.json TEST/runs/queue-001 --mode queue
```

## 检查输出

读取 runs/fixture-001/map.json。variables 是变量词典，config.operators 和脚本的算子约束组成语法，relations 的每行依次为输出、左输入、运算符、右输入，corpus 记录候选及判定。half_sum 和 half_diff 表示和或差的一半。states 的 recovery 给出按顺序执行的 relations 零基索引，transitions 使用 states 零基索引。正向推导从 seed 按 relations 作闭包。状态枚举覆盖非空且大小不超过初始集合的集合。enumeration_complete 只指已生成关系库内的这个范围。stop 是生成阶段的停止原因。

queue 模式不联网，将第一轮新含义的请求存入 corpus 中的 payload，全部标为未决。后续层依赖实际判断。

复核 Q,p,c → Q,p,u → Q,p,m 两次换元。用独立数值程序核对反向路径，并检查少一个变量时何处失败。fixture 内含硬编码答案，只测工程正确性。真实数据的注册恒等式要先核对来源和逐行误差，脚本假定它们成立。

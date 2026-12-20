# 制造业研究执行指南 | 协调者使用

主实验只用本地知识表、训练代码与确定性数学运算。先按[离线教程](local-training.md)重跑教学算例。以下命令在 skills/research-protocol 目录运行，WORK 表示仓库外的私人路径。切换版本时另开目录并保留原始记录和旧代码。

```sh
python scripts/project.py init WORK --plan logic-map
python scripts/project.py status WORK
```

读取 PROTOCOL.md。对接 Research Kingdom 的 academic_records.py，沿用原工作 ID。将 knowledge/A、knowledge/B 各自替换为独立审核、只含该组训练折的四张表。检查 scripts/blind_study.py 中的 ROLES 基础角色映射，只能依据字段字典调整，记录修改并在两组运行前一并锁定。切勿把生产工人数据和全员数据混为同一角色。实际观测、答案及预期结论放在训练目录之外。

填好 SOURCES.md、DESIGN.json、KEY.md、SPLITS.md 和 ENDPOINTS.md。SPLITS.md 登记领域、关系族、等价组、节点和上下游泄漏审计，预留开发折与真正的未见测试折。保存两组训练文件清单及独立摘要。先比对公式、单位、口径、许可与已有暴露情况。

```sh
python scripts/project.py lock WORK
python scripts/blind_study.py prepare WORK
python scripts/blind_study.py verify WORK
python scripts/blind_study.py local WORK --arm A
python scripts/blind_study.py local WORK --arm B
```

保管人将 prepare 摘要独立存档。两组分别从本组训练目录和预设种子生成 weights.json 与 map.json。不得将项目文档作为模型输入。若角色未覆盖或图未增长，报告未知率，保留未决公式，禁止根据保留结果改词典。不得将示例表的运行包装成正式发现。已完成的组无需重新训练，冻结时自动重放。中断后保留部分文件用于诊断，按同一锁在干净工作副本重跑。

独立复核并填写 SELECTION.md 和 ADJUDICATION.md 后运行第一条。复核两臂本地权重、候选、恢复路径和摘要，再开启主库答案与保留结果。完成 N_RESULTS.md 与 TRANSFER.md 后才运行第二条，核对通过才打开 BLS 保留结果。

```sh
python scripts/blind_study.py candidates WORK
python scripts/blind_study.py external WORK
```

程序不替代人工权限隔离、语义裁决和经济验证。更新 STATUS.md、EVIDENCE.md 和 HANDOFF.md。主研究结束无需任何网络模型。若已授权单独的 API 对照，在候选冻结后才设置 LOGIC_API_URL、LOGIC_MODEL、LOGIC_API_KEY，并使用 run WORK --arm A --live 或 B。对照仅写到各组 api-comparison 子目录，不得用于本地训练、候选筛选或代替本地冻结。queue 仍可离线检查第一层请求。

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

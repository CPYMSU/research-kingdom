# MK Research Synthesis · 科研综合与理论构建

把不同研究中有来源的发现放在一起，检验它们能共同推出什么、哪些结论相互冲突，以及下一项研究最需要区分哪两种解释。

[独立 Skill](SKILL.md) · [十个 Agent](agents) · [示例与运行命令](references/replay.md) · [证据与理论发现](references/discovery.md) · [数学模型](references/models.md) · [盲测](references/blind.md)

安装后调用 `$mk-research-synthesis`。也可以在 Research Kingdom 运行 `python skills/research-kingdom/scripts/guide.py route synthesis` 读取调度说明。

```sh
npx skills add CPYMSU/research-kingdom --skill mk-research-synthesis
```

在本目录用 Python 3.10 以上版本运行。输出位置应为全新的私有目录。

```sh
python scripts/synthesis.py discover examples/portfolio.json /tmp/mk-synthesis-example
python -m unittest discover -s tests -v
```

## 例子

五份虚构材料分别涉及产能、就业、劳动收入、另一组工厂的相反结果和未兑现的预测。给定示例中的假设，三项关系合成后得到三期反馈方程。两份材料共享一个证据来源，另一条路径混用了不同样本。程序保留这些问题，示例的最终状态为 hold。

| 环节 | 会得到什么 |
| --- | --- |
| 跨论文发现 | 引文定位、共同原因、竞争解释、反馈路径、证据冲突与缺口 |
| 模型统一 | 单位换算、时滞、仿射关系合成、敏感度、收缩条件和不兼容原因 |
| 理论记录 | 每条路径的取舍、假设、反例和可区分的预测 |
| 独立测试 | 共同理论重建、推理排序、缺失环节、竞争理论四组盲读，加一项留出预测 |
| 学位论文与专著 | 交回 Research Kingdom 的研究记录，保留作者原文及尚未完成的推导 |

程序需要经过核对的结构化输入。原文抽取、构思理论、检查经济含义和确认读者隔离由相应研究人员或 Agent 执行。模型部分自动处理单输入仿射方程，其他模型按专门方法另行验证。程序不自动授予学术评分，也不会把示例当作真实验证。

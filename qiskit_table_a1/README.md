# 用 Qiskit 复现 Table A1

本目录实现论文 *Adaptive four-copy measurement of three-tangle and concurrence* Figure 1 的两副本 singlet 检验和后续两次四副本 spin-zero 检验。[results.json](results.json) 保存了五个态的理想仿真结果。

## 安装和运行

已在 Python 3.13.7、Qiskit 2.6.2 和 Qiskit Aer 0.18.4 上验证。进入本目录后执行：

```sh
python -m pip install -r requirements.txt
python ghz.py
python k_state.py
python bell_ab_zero_c.py
python w_state.py
python omega.py
```

五个脚本依次对应 GHZ、K、AB 上的 Bell 态与 C 上的零态、W 和 Ω。每个脚本输出 JSON，并用 Table A1 的解析值核对结果。如果任一字段超出浮点容差，脚本会以错误退出。

## 输出和电路

- `p` 给出 A、B、C 分别首测时读到 `11` 的概率。
- `q` 给出三阶段均通过的概率。`tau` 由 `sqrt(96*q)` 得到。
- `pair_concurrence_squared` 按 CKW 关系给出 AB、AC、BC 三对约化态的 concurrence 平方。

三个局部门作用在不同参与方上。理想仿真先施加全部局部门，再用自适应电路的通过条件筛选联合读出。论文的 `1100` 按副本顺序书写，副本 1 写入 Qiskit 经典寄存器的最低有效位，所以对应整数 `3`。

需要模拟逐次测量和反馈时，可在任一脚本中加上 `--shots-per-batch`。以下命令对 A、B、C 三种首测顺序各运行 4096 轮，输出点击计数及合并后的估计值。

```sh
python omega.py --shots-per-batch 4096 --seed 730
```

抽样默认先制备两份副本，通过首测时才制备另外两份。加上 `--upfront` 可按 Figure 1 在开头制备全部四份。抽样输出保留原始估计，有限统计波动可能使 concurrence 平方估计超出物理区间。抽样在本地 Aer 上运行。

参考 [Qiskit 动态电路文档](https://quantum.cloud.ibm.com/docs/en/qiskit/classical-feedforward-and-control-flow)和 [Statevector 接口](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.quantum_info.Statevector)。

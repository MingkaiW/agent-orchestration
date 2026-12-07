# Task #2 回传 Query（UTF-8 无损版）

- 来源说明：基于本地可读骨架（Dify 会话 `conversation_id=5405763f-14eb-4218-9246-7a8793fee38d`）与 `PINN\test exp` 任务上下文进行忠实重构（原云端存档中文已被四连问号污染）。
- 关联会话：`subagent_2` / `user=shared-project-session` / `conversation_id=5405763f-14eb-4218-9246-7a8793fee38d`
- 编码目标：UTF-8（无 BOM）

## 编码自检

- 非 ASCII（含中文/符号）字符：556
- 连续异常问号（四连问号）：0
- 覆盖内容：中文、英文、数字、数学符号（如 `θ^2`）与几何名词（`S3/H3/S2xR/H2xR/Nil/Sol/SL2Tilde`）

---

请你基于 `D:\PHD topic\PINN\test exp` 的内容做一次深度诊断，并给出下一步研究建议。

研究目标/任务
我们在做 Thurston 几何（S3, H3, S2xR, H2xR, Nil, Sol, SL2Tilde）上的 synthetic metric-energy regression，对比 Euclidean MLP baseline，并评估 legacy feature lift 与 strict geometry primitives 两条路线。

数据说明
每类几何 4096 样本，train/val/test=70/15/15%，noise_std=0.02，master_seed=20260922，split_seed=314159。目标都是对应几何上的 metric-energy 标量：例如 S3 的 `θ^2+...`，H3 为双曲距离构造，product 几何包含 base+fiber 项，Nil/ Sol/ SL2Tilde 含群结构与 base-fiber coupling 项。

代码结构与实现要点
- `generate_metric_energy_data.py`：数据生成与 manifest。
- `model_sample.py`：含 Euclidean MLP control 与 geometry-aware feature lifts；Nil/Sol/SL2Tilde 的 lift 更依赖局部图与 manifold layers。
- `geometry_primitives/`：包含 E3/S3 的 `Exp/Log`，H3、H2xR 的 Poincare/Mobius，S2xR product primitive，Nil 的 Lie group chart + numeric Riemannian，以及 Sol/SL2Tilde 的 numeric local `Exp/Log/transport/Laplacian`。其中 Sol/SL2Tilde 目前主要依赖 numeric local `Log/transport`。
- `run_metric_energy_experiments.py`：多 seed 训练，hidden_dim=64, depth=3, batch=128, lr=1e-3, weight_decay=1e-5, max epochs=120, patience=20；比较 `legacy_lift` 与 `strict_primitives`；优化器为 PrimitiveAwareAdam + manifold gradient/retraction；测试指标为 RMSE/MAE/MSE/R2。

关键实验结果
legacy_lift（10 seeds）相对 Euclidean baseline 的 RMSE improvement：
S3 2.58%, H3 73.32%, S2xR 1.29%, H2xR 50.68%, Nil 33.40%, Sol 63.86%, SL2Tilde 45.26%。

strict_primitives（10 seeds）：
S3 20.40%, H3 95.17%, H2xR 92.40%, Nil 57.72%, Sol 60.27%, SL2Tilde 48.85%，但 S2xR 为 -54.45%（显著退化）。

legacy 与 strict 的 RMSE change：
S3 +13.69%, H3 +81.66%, H2xR +84.44%, Nil +36.41%, Sol -9.91%, SL2Tilde +6.57%, S2xR -62.64%。

我们观察到在 spherical baseline/stage A 中，切换到 atlas strict 后，S2xR/S3 出现明显不稳定与退化（约 43.36% / 11.76% 量级波动）。

当前问题
- 这个 metric-energy toy benchmark 中，不同 feature 选择是否导致了可识别性/可优化性差异？
- strict 路线下 hidden_dim 是否偏小，导致表达能力不足？
- 是否存在训练/验证划分导致的 seed stability、OOD、chart boundary、cut locus 相关问题，从而放大 strict-level 数值误差？
- 是否需要重新审视 riemannian strict、group chart 与 numeric local 的一致性假设？

请重点回答：
1) 为什么会出现上述跨几何的性能分化？
2) strict 相对 legacy 的优势与失败边界分别是什么？
3) S2xR strict 退化的最可能机制是什么（初始化/atlas/数值稳定性）？
4) 对 Sol/SL2Tilde numeric local 路线应如何改造最稳妥？
5) 下一轮实验应如何设计（优先级、对照组与 ablation 清单）？

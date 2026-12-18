# Deep Learning Solvers for the Linear Assignment Problem in Multi-Object Tracking

Source: https://dohaison.github.io/blog/2026/DL-LAP/
Date: 2026-11-18
Tags: MOT, LAP, GLMB, deep-learning

> This post summarizes the paper *Towards Deep Learning-Based Linear Assignment Problem Solvers for Multi-Object Tracking*, presented at ICCAIS 2026. We study CNN-, GNN-, and GLAN-based solvers as a replacement for the Hungarian algorithm and introduce a **cost-matrix embedding** so that a single model handles cost matrices of any size, as required in tracking where the number of objects changes over time.

[![Video thumbnail](https://i.ytimg.com/vi/k9u3P5HGOa8/hqdefault.jpg)](https://www.youtube.com/watch?v=k9u3P5HGOa8)

---

### 1. Introduction

At every time step a tracker assigns sensor measurements to the objects it follows. Frameworks such as the generalized labeled multi-Bernoulli (GLMB) filter do this through many association hypotheses, and each hypothesis is a **linear assignment problem (LAP)**: a one-to-one mapping between two sets at minimum total cost. The Hungarian algorithm solves it exactly in \(\mathcal{O}(N^3)\) time but is sequential and non-differentiable.

Neural networks replace the iterative search with one forward pass and output a continuous score matrix. Three designs exist: a **CNN** (Lee et al.) that classifies the assignment of each row of the cost matrix, a **GNN** (Aironi et al.) on a bipartite graph with one node per row and column, and **GLAN** (Liu et al.) that labels the edges of that graph. Tracking needs matrices of varying size. CNN and GNN assume a fixed input shape, while GLAN accepts any size. Our embedding removes this limitation for CNN and GNN.

---

### 2. Method

#### 2.1 Cost-matrix embedding

An \(m\times n\) cost matrix is padded to a common size \(N\ge\max(m,n)\):

 \[\widetilde{c}_{ij}= \begin{cases} c_{ij}, & i\le m,\; j\le n,\\ \alpha, & \text{otherwise}. \end{cases}\]

Costs are normalized to \([0,1]\) and \(\alpha=10\). Because \(\alpha\) exceeds every original cost, an optimal assignment of the padded matrix contains exactly \(\min(m,n)\) original pairs, so the Hungarian algorithm on the padded matrix gives the ground truth, and cropping a prediction back to \(m\times n\) recovers the original problem. The architectures stay unchanged, and a model trained once for size \(N\) serves every smaller matrix.

#### 2.2 Solvers and post-processing

- **CNN** takes the \(N\times N\) matrix and predicts a score vector per row. **GNN** takes whole rows and columns as node features and runs message passing. Both need the embedding.
- **GLAN** starts from one cost per edge, alternates node and edge updates, and needs no embedding.

The raw discretization of the scores does not enforce the one-to-one constraints, so each model applies a greedy collision-avoidance rule. CNN keeps the lowest-cost pair per column, GNN keeps the highest-score pair per row, and GLAN locks high-confidence edges first. The remaining rows and columns are then matched greedily.

---

### 3. Synthetic experiments

The dataset has 500,000 random cost matrices split 0.7 : 0.2 : 0.1. We report per-object accuracy \(A_o\) and full-assignment accuracy \(A_f\), before post-processing (superscript \(R\)) and after it (superscript \(P\)), and the ratio \(V^R\) of raw predictions that are already feasible. All values are percentages.

**Table 1.** \(A_o^P\) of CNN and GNN without and with the embedding.

| Model | Method | 2×2 | 4×4 | 16×16 | 64×64 |
| --- | --- | --- | --- | --- | --- |
| CNN | w/o embedding | 90.0 | 61.3 | 33.4 | **32.4** |
| CNN | w/ embedding | **90.4** | **77.3** | **50.9** | 26.1 |
| GNN | w/o embedding | 97.7 | 78.9 | 48.7 | **2.3** |
| GNN | w/ embedding | **99.9** | **93.7** | **72.0** | **2.3** |

The embedding helps at small and medium sizes for both models, and the other metrics follow the same trend. At 64×64 the CNN with the embedding drops below the one without it and the GNN collapses in both settings, so these two architectures do not scale reliably to large instances.

**Table 2.** Solver comparison at \(N=64\). Time covers the embedding, forward pass, discretization, and post-processing.

| Solver | \(A_o^R\) | \(A_o^P\) | \(A_f^R\) | \(A_f^P\) | \(V^R\) | Time (µs) |
| --- | --- | --- | --- | --- | --- | --- |
| CNN | 41.3 | 26.1 | **9.0** | 4.3 | **11.5** | 968.7 |
| GNN | 3.5 | 2.3 | 2.1 | 0.2 | 2.1 | **105.9** |
| GLAN | **74.0** | **71.8** | 5.1 | **6.5** | 10.4 | 139.8 |
| Hungarian (Python) | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 42549.4 |
| Hungarian (C++) | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | **32.9** |

GLAN has the best per-object accuracy among the networks. All networks beat the Python Hungarian in speed but not the C++ one, and the greedy post-processing is the main cost to remove next.

---

### 4. Tracking on WILDTRACK

The solvers replace the assignment step of a GLMB tracker on WILDTRACK, using 3DROM ground-plane detections and a constant-velocity model. All trackers are evaluated on the final 40 frames and share the same detections and filter, so they differ only in the LAP solver. CNN and GNN use the embedding with \(N=64\).

**Table 3.** Tracking with the 3DROM detector. The last three rows are end-to-end deep learning trackers re-run from their official code.

| Tracker | FP ↓ | FN ↓ | IDs ↓ | IDF1 ↑ | MOTA ↑ |
| --- | --- | --- | --- | --- | --- |
| GLMB CNN | **23** | 751 | 92 | 14.6 | 9.0 |
| GLMB GNN | 45 | 689 | 152 | 13.7 | 6.9 |
| GLMB GLAN | 48 | 82 | 23 | 88.4 | 83.9 |
| GLMB Hungarian | 30 | 65 | **4** | 94.4 | 89.6 |
| ReST | 75 | **54** | 29 | 85.9 | 83.4 |
| EarlyBird | 42 | 63 | 6 | 92.8 | 88.3 |
| TrackTacular | 31 | 57 | 7 | **94.5** | **90.0** |

GLAN transfers best, reaching IDF1 of 88.4 and MOTA of 83.9, close to the Hungarian reference and comparable to the deep learning trackers. CNN and GNN produce many misses and identity switches.

---

### 5. Conclusions

The embedding lets one CNN or GNN serve any matrix size up to its target dimension and improves accuracy at small and medium sizes. GLAN is the strongest solver and approaches the Hungarian reference inside a GLMB tracker. Future work targets better models, faster post-processing, and end-to-end training through the differentiable score matrix. The LAP is also the building block of [PMV](https://dohaison.github.io/blog/2026/PMV-GLMB/), where every camera contributes one assignment problem.

---

### Citation

If you use this work, please cite:

```
@INPROCEEDINGS{Vu2026ICCAIS,
    author={Vu, Chu Tam and Quynh, Tran Thi Thuy and Son, Do Hai},
    booktitle={International Conference on Control, Automation and Information Sciences (ICCAIS)},
    title={Towards Deep Learning-Based Linear Assignment Problem Solvers for Multi-Object Tracking},
    year={2026},
    month = {November},
    pages={296-301},
    location = {Kita Kyushu, Japan}
}
```

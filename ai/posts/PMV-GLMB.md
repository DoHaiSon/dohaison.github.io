# PMV: Parallelizable Multi-View Data Association for the GLMB Filter

Source: https://dohaison.github.io/blog/2026/PMV-GLMB/
Date: 2026-11-20
Tags: MOT, GLMB, multi-view

> **PMV** is a parallelizable multi-view data association sampler for the multi-sensor generalized labeled multi-Bernoulli (MS-GLMB) filter. By conditioning on the existence of sampled objects, it splits the multi-dimensional assignment problem (MDAP) into independent per-camera linear assignments that run in parallel. The tracker is training-free, reaches up to 10 to 100 times higher speed than existing GLMB-based baselines, and keeps working when cameras go offline.

Project page: [PMV-GLMB demo](https://dohaison.github.io/PMV_GLMB/) · Code: [GitHub](https://github.com/DoHaiSon/PMV_GLMB)

[![Video thumbnail](https://i.ytimg.com/vi/MAr5DnXvznI/hqdefault.jpg)](https://www.youtube.com/watch?v=MAr5DnXvznI)

---

### 1. Multi-view tracking and the MDAP bottleneck

Multi-view multi-object tracking (MV-MOT) estimates the trajectories of many objects seen by several cameras under real-time constraints. Occlusions, missed detections, and camera variability make it unclear which detection in which view belongs to which object.

The labeled random finite set (LRFS) framework handles this uncertainty in a Bayesian way. Within it, the MS-GLMB filter is a powerful solution, but its main cost is data association. Fusing several cameras at the measurement level turns association into an MDAP, which is NP-hard. Existing solvers rely on sequential Markov chain Monte Carlo sampling. This limits speed and also reduces the diversity of the association solutions, especially under occlusions.

![System model of the multi-view tracking pipeline](https://dohaison.github.io/assets/img/MOT/pmv_system_model.png) *Figure 1. System model. 2D detections from each camera enter one multi-view tracker with prediction, data association, update, and density pruning, and the output is ground-plane trajectories or 3D ellipsoids.*

---

### 2. The PMV idea

PMV makes the sampling parallel in two steps.

- **Decomposition.** Given the sampled existence of objects, the MDAP splits into independent linear assignment problems (LAPs), one for each camera.
- **Exploitation and exploration.** Each LAP is solved by a parallel sampler that mixes a deterministic branch, which exploits the best assignments, with a stochastic branch, which explores alternative ones. Mixing the two keeps the set of association solutions diverse.

Since no learning phase is needed, the filter can be deployed immediately and supports dynamic camera configurations, even when a large fraction of cameras is offline.

---

### 3. Tracking demonstrations

Results are shown on two datasets: WILDTRACK, with 7 cameras and a dense crowd of pedestrians, and the Curtin Multi-Camera (CMC) dataset, which includes standing, jumping, and falling objects. Full tracking videos for every sequence are on the [project page](https://dohaison.github.io/PMV_GLMB/).

![WILDTRACK tracking preview](https://dohaison.github.io/assets/img/MOT/pmv_wildtrack_demo.png) *Figure 2. WILDTRACK: high-density outdoor pedestrian tracking.*

![CMC tracking preview](https://dohaison.github.io/assets/img/MOT/pmv_cmc_demo.png) *Figure 3. CMC dataset: multi-state tracking with 3D ellipsoid estimates.*

---

### 4. Results on WILDTRACK

**Table 1.** Results with the FairMOT detector.

| Tracker | MOTA (%) | IDF1 (%) | OSPA\(^{(2)}\) | FPS |
| --- | --- | --- | --- | --- |
| **PMV (ours)** | **58.7** | **70.4** | **0.69** | **32.17** |
| MV-GLMB-AB [1] | 51.3 | 62.8 | 0.75 | 0.35 |
| MV-LMB-AB [2] | 54.8 | 64.4 | 0.74 | 4.38 |
| MS-GLMB [3] | 38.9 | 49.2 | 0.81 | 7.89 |

PMV improves accuracy and runs far faster than the sequential samplers. The paper also reports competitive performance against recent deep learning trackers, and results on the CMC sequences with the same trend.

---

### References

1. Ma et al., *Information Fusion*, 2024. [doi:10.1016/j.inffus.2024.102496](https://doi.org/10.1016/j.inffus.2024.102496)
2. Nguyen et al., *ICCAIS*, 2024. [doi:10.1109/ICCAIS63750.2024.10814366](https://doi.org/10.1109/ICCAIS63750.2024.10814366)
3. Vo et al., *IEEE Transactions on Signal Processing*, 2019. [doi:10.1109/TSP.2019.2946023](https://doi.org/10.1109/TSP.2019.2946023)

---

### Citation

If you use this work, please cite:

```
@article{Son2026PMV,
  title={Parallelizable Multi-View Generalized Labeled Multi-Bernoulli Filter},
  author={Son, Do Hai and Nguyen, Tran Thien Dat and Nguyen, Hoa Van and Vo, Ba Tuong and Vo, Ba-Ngu},
  journal={arXiv preprint arXiv:2612.09617},
  month={December},
  year={2026}
}
```

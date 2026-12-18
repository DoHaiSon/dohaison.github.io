# Multi-Object Tracking

Source: https://dohaison.github.io/projects/Multi_object_tracking/
Category: Work
Summary: Labeled random finite set filters for multi-sensor multi-object tracking

Cameras, radars, lidars, sonars, and bearing-only sensors are now everywhere: on streets and campuses, in vehicles and robots, and across smart-city infrastructure. Each of them produces a stream of detections frame after frame. *Multi-object tracking* (MOT) turns these raw streams into what applications actually need: how many objects are present, where they are, and which trajectory belongs to which object over time.

The difficulty grows with the number of sensors. Objects appear and leave at unknown times, detectors miss objects and report false alarms, detections carry no identity labels, and the cost of matching detections across many sensors grows very quickly. This project addresses MOT within the *labeled random finite set* (LRFS) framework, which gives a principled Bayesian treatment of all of these effects at once.

The project aims to provide tracking tools that are principled, scalable to many sensors, and practical to deploy, from multi-camera monitoring today towards heterogeneous and distributed sensor networks.

Research themes

**01** Foundations

#### Bayesian multi-object filtering with labeled random finite sets

LRFS · GLMB filter · Bayesian recursion

The LRFS framework treats the whole collection of objects as a single set-valued random variable and propagates it with a rigorous Bayesian recursion. Births, deaths, missed detections, and false alarms are part of the model rather than handled by ad hoc rules.

Within this framework, the generalized labeled multi-Bernoulli (GLMB) filter jointly estimates the number of objects and their labeled trajectories. In the multi-sensor setting its main cost is data association, which drives the themes below.

Blog: [PMV](https://dohaison.github.io/blog/2026/PMV-GLMB/), [DL-based LAP](https://dohaison.github.io/blog/2026/DL-LAP/).

![Labeled random finite sets: detections with clutter and misses, the GLMB recursion and labeled tracks](https://dohaison.github.io/assets/img/MOT/mot_card_lrfs.webp)

Detections with clutter and misses, the GLMB recursion & labeled tracks over time.

**02** Multi-view fusion

#### Scalable fusion of many cameras

PMV-GLMB · Multi-dimensional assignment · Parallel sampling

Fusing several cameras at the measurement level turns data association into a multi-dimensional assignment problem (MDAP), which is NP-hard and hard to scale. The parallelizable multi-view GLMB (PMV-GLMB) filter conditions on the existence of sampled objects, which splits the MDAP into independent per-camera assignments solved by a parallel exploitation-exploration sampler.

The tracker is training-free and supports camera configurations that change over time. Experiments on WILDTRACK and the Curtin Multi-Camera (CMC) dataset show improved accuracy and computational efficiency over existing GLMB-based methods, and performance competitive with recent deep learning trackers.

Son et al., [arXiv (2026)](https://dohaison.github.io/assets/pdf/2026_InfoFusion.pdf); Demo: [PMV-GLMB](https://dohaison.github.io/PMV_GLMB/).

![PMV-GLMB system model and tracking results on WILDTRACK and CMC](https://dohaison.github.io/assets/img/MOT/mot_card_pmv.png)

PMV-GLMB system model & multi-camera tracking on WILDTRACK and CMC.

**03** Learning meets Bayes

#### Deep learning solvers inside a Bayesian tracker

CNN · GNN · GLAN · Cost-matrix embedding

Each per-camera assignment is a linear assignment problem (LAP), normally solved by the Hungarian algorithm. This theme studies CNN-, GNN-, and GLAN-based neural solvers, with a cost-matrix embedding scheme that lets them handle inputs of varying size, while the GLMB filter keeps the overall estimate principled.

GLAN gives the best solver accuracy among the three. Inside a GLMB tracker it reaches estimation accuracy close to the Hungarian reference and comparable to recent deep learning trackers on WILDTRACK.

Vu, Quynh, Son, [ICCAIS (2026)](https://dohaison.github.io/assets/pdf/2026_ICCAIS.pdf); Blog: [DL-based LAP](https://dohaison.github.io/blog/2026/DL-LAP/).

![Assignment cost matrices, the multi-sensor GLMB filter and the neural LAP solver pipeline](https://dohaison.github.io/assets/img/MOT/mot_card_lap.webp)

Cost matrices mapped to assignments by a neural solver inside the GLMB tracker.

**04** Next directions

#### Heterogeneous and distributed sensing

Multi-modal fusion · Distributed tracking · Real-time

The same labeled multi-object filter can take measurements from very different sensors. A next step for the project is to extend the multi-view ideas beyond cameras, so that radars, lidars, sonars, and bearing-only sensors can be fused in one tracker.

Alongside this, the project looks at sensor networks that change over time and at spreading the tracking work across networked nodes, so that the filter keeps running in real time as the number of sensors and objects grows.

Ongoing direction.

![Many sensor types feeding one labeled multi-object filter](https://dohaison.github.io/assets/img/MOT/mot_card_next.webp)

Many sensor types, one labeled multi-object filter.

Publications

#### Journals

1. **Do Hai Son**, Tran Thien Dat Nguyen, Hoa Van Nguyen, Ba Tuong Vo, and Ba-Ngu Vo. *[Parallelizable Multi-View Generalized Labeled Multi-Bernoulli Filter](https://dohaison.github.io/assets/pdf/2026_InfoFusion.pdf)*. **arXiv preprint**, November 2026.

#### Conferences

1. Chu Tam Vu, Tran Thi Thuy Quynh, and **Do Hai Son**. *[Towards Deep Learning-Based Linear Assignment Problem Solvers for Multi-Object Tracking](https://dohaison.github.io/assets/pdf/2026_ICCAIS.pdf)*. **In International Conference on Control, Automation and Information Sciences (ICCAIS)**, Kita Kyushu, Japan, November 2026.

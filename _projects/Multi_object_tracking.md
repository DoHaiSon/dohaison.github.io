---
layout: page
title: Multi-Object Tracking
description: Labeled random finite set filters for multi-sensor multi-object tracking
img: assets/img/MOT/mot_hero.png
importance: 1
category: Work
---

<p>Cameras, radars, lidars, sonars, and bearing-only sensors all produce a stream of detections frame after frame. <em>Multi-object tracking</em> (MOT) aims to transform these raw detection streams into joint estimates of object counts and their spatial trajectories over time.</p>

<p>Objects enter and leave scenes at unknown times, detectors produce false alarms or miss objects entirely, and detections lack object identity labels. My research addresses multi-object tracking within the <em>labeled random finite set</em> (LRFS) framework, treating object collections as set-valued random variables under a rigorous Bayesian recursion. The focus is on scalable multi-sensor fusion, where the data association step is the main computational bottleneck.</p>

<p>Our solutions span parallelizable multi-view filtering based on the generalized labeled multi-Bernoulli (GLMB) filter, and deep learning-based solvers for the assignment problems that arise inside the filter.</p>

<div class="avt2">

  <div class="avt2-head">
    <div class="eyebrow">Our Research Approaches</div>
  </div>

  <!-- SOLUTION 01 -->
  <div class="sol">
    <div class="sol-copy">
      <div class="sol-index"><b>01</b> Multi-View Fusion</div>
      <h3>Parallelizable Multi-View GLMB Filter</h3>
      <span class="en">PMV-GLMB · Multi-Dimensional Assignment · Parallel Sampling</span>
      <p>Fusing several cameras at the measurement level turns data association into a multi-dimensional assignment problem (MDAP), which is NP-hard and hard to scale. We propose a parallelizable multi-view (PMV) multi-object estimation solution built on the GLMB filter.</p>
      <p>By conditioning on the existence of sampled objects, the MDAP decomposes into independent per-camera assignments. These are solved with a parallel exploitation-exploration sampler. Experiments show improved accuracy and computational efficiency over existing GLMB-based methods, support for dynamic camera configurations, and competitive performance against recent deep learning trackers.</p>
      <div class="refs">Son et al., <a href="{{ 'assets/pdf/2026_InfoFusion.pdf' | relative_url }}">arXiv (2026)</a>; Demo: <a href="https://dohaison.github.io/PMV_GLMB/">PMV-GLMB</a>; Blog: <a href="{% post_url 2026-11-20-PMV-GLMB %}">PMV</a>.</div>
    </div>
    <div class="fig-card">
      <img class="figimg" src="{{ 'assets/img/MOT/mot_fusion.png' | relative_url }}" alt="Heterogeneous sensors fused at the measurement level by a single multi-sensor filter">
      <div class="fig-cap">Multi-view detections enter one filter and leave as labeled trajectories.</div>
    </div>
  </div>

  <!-- SOLUTION 02 -->
  <div class="sol flip">
    <div class="sol-copy">
      <div class="sol-index"><b>02</b> Learning-Based Assignment</div>
      <h3>Deep Learning Solvers for the Linear Assignment Problem</h3>
      <span class="en">CNN · GNN · GLAN · Cost-Matrix Embedding</span>
      <p>Each per-camera assignment is a linear assignment problem (LAP), normally solved by the Hungarian algorithm. We investigate CNN-, GNN-, and GLAN-based neural solvers and propose a cost-matrix embedding scheme that lets them handle variable-sized inputs.</p>
      <p>Experiments show improved solver accuracy, with GLAN achieving the best performance. Integrated into a GLMB tracker, it reaches estimation accuracy close to the Hungarian reference and comparable to recent deep learning trackers on the WILDTRACK dataset.</p>
      <div class="refs">Vu, Quynh, Son, <a href="{{ 'assets/pdf/2026_ICCAIS.pdf' | relative_url }}">ICCAIS (2026)</a>; Blog: <a href="{% post_url 2026-11-19-DL-LAP %}">DL-based LAP</a>.</div>
    </div>
    <div class="fig-card">
      <img class="figimg" src="{{ 'assets/img/MOT/mot_mdap.png' | relative_url }}" alt="Assignment cost layer with one selected assignment per object">
      <div class="fig-cap">A cost matrix mapped to a feasible assignment by a neural solver.</div>
    </div>
  </div>

  <div class="avt2-head">
    <div class="eyebrow">Publications</div>
  </div>

  <div class="pub-section">
    <h3>Journals</h3>
    <ol class="pub-list">
      <li>
        <strong>Do Hai Son</strong>, Tran Thien Dat Nguyen, Hoa Van Nguyen, Ba Tuong Vo, and Ba-Ngu Vo. <em><a class="general" href="{{ 'assets/pdf/2026_InfoFusion.pdf' | relative_url }}">Parallelizable Multi-View Generalized Labeled Multi-Bernoulli Filter</a></em>. <strong>arXiv preprint</strong>, November 2026.
      </li>
    </ol>

    <h3>Conferences</h3>
    <ol class="pub-list">
      <li>
        Chu Tam Vu, Tran Thi Thuy Quynh, and <strong>Do Hai Son</strong>. <em><a class="general" href="{{ 'assets/pdf/2026_ICCAIS.pdf' | relative_url }}">Towards Deep Learning-Based Linear Assignment Problem Solvers for Multi-Object Tracking</a></em>. <strong>In International Conference on Control, Automation and Information Sciences (ICCAIS)</strong>, Kita Kyushu, Japan, November 2026.
      </li>
    </ol>
  </div>

</div>
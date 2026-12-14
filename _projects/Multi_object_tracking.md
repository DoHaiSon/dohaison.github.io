---
layout: page
title: Multi-Object Tracking
description: Labeled random finite set filters for multi-sensor multi-object tracking
img: assets/img/MOT/mot_hero.png
importance: 1
category: Work
---



<p>Cameras, radars, lidars, sonars, and bearing-only sensors are now everywhere: on streets and campuses, in vehicles and robots, and across smart-city infrastructure. Each of them produces a stream of detections frame after frame. <em>Multi-object tracking</em> (MOT) turns these raw streams into what applications actually need: how many objects are present, where they are, and which trajectory belongs to which object over time.</p>

<p>The difficulty grows with the number of sensors. Objects appear and leave at unknown times, detectors miss objects and report false alarms, detections carry no identity labels, and the cost of matching detections across many sensors grows very quickly. This project addresses MOT within the <em>labeled random finite set</em> (LRFS) framework, which gives a principled Bayesian treatment of all of these effects at once.</p>

<p>The project aims to provide tracking tools that are principled, scalable to many sensors, and practical to deploy, from multi-camera monitoring today towards heterogeneous and distributed sensor networks.</p>

<div class="avt2">

  <div class="avt2-head">
    <div class="eyebrow">Research themes</div>
  </div>

  <!-- THEME 01 -->
  <div class="sol">
    <div class="sol-copy">
      <div class="sol-index"><b>01</b> Foundations</div>
      <h3>Bayesian multi-object filtering with labeled random finite sets</h3>
      <span class="en">LRFS · GLMB filter · Bayesian recursion</span>
      <p>The LRFS framework treats the whole collection of objects as a single set-valued random variable and propagates it with a rigorous Bayesian recursion. Births, deaths, missed detections, and false alarms are part of the model rather than handled by ad hoc rules.</p>
      <p>Within this framework, the generalized labeled multi-Bernoulli (GLMB) filter jointly estimates the number of objects and their labeled trajectories. In the multi-sensor setting its main cost is data association, which drives the themes below.</p>
      <div class="refs">Blog: <a href="{% post_url 2026-11-20-PMV-GLMB %}">PMV</a>, <a href="{% post_url 2026-11-19-DL-LAP %}">DL-based LAP</a>.</div>
    </div>
    <div class="fig-card">
      <img class="figimg" src="{{ 'assets/img/MOT/mot_card_lrfs.webp' | relative_url }}" alt="Labeled random finite sets: detections with clutter and misses, the GLMB recursion and labeled tracks">
      <div class="fig-cap">Detections with clutter and misses, the GLMB recursion &amp; labeled tracks over time.</div>
    </div>
  </div>

  <!-- THEME 02 -->
  <div class="sol flip">
    <div class="sol-copy">
      <div class="sol-index"><b>02</b> Multi-view fusion</div>
      <h3>Scalable fusion of many cameras</h3>
      <span class="en">PMV-GLMB · Multi-dimensional assignment · Parallel sampling</span>
      <p>Fusing several cameras at the measurement level turns data association into a multi-dimensional assignment problem (MDAP), which is NP-hard and hard to scale. The parallelizable multi-view GLMB (PMV-GLMB) filter conditions on the existence of sampled objects, which splits the MDAP into independent per-camera assignments solved by a parallel exploitation-exploration sampler.</p>
      <p>The tracker is training-free and supports camera configurations that change over time. Experiments on WILDTRACK and the Curtin Multi-Camera (CMC) dataset show improved accuracy and computational efficiency over existing GLMB-based methods, and performance competitive with recent deep learning trackers.</p>
      <div class="refs">Son et al., <a href="{{ 'assets/pdf/2026_InfoFusion.pdf' | relative_url }}">arXiv (2026)</a>; Demo: <a href="https://dohaison.github.io/PMV_GLMB/">PMV-GLMB</a>.</div>
    </div>
    <div class="fig-card">
      <img class="figimg" src="{{ 'assets/img/MOT/mot_card_pmv.png' | relative_url }}" alt="PMV-GLMB system model and tracking results on WILDTRACK and CMC">
      <div class="fig-cap">PMV-GLMB system model &amp; multi-camera tracking on WILDTRACK and CMC.</div>
    </div>
  </div>

  <!-- THEME 03 -->
  <div class="sol">
    <div class="sol-copy">
      <div class="sol-index"><b>03</b> Learning meets Bayes</div>
      <h3>Deep learning solvers inside a Bayesian tracker</h3>
      <span class="en">CNN · GNN · GLAN · Cost-matrix embedding</span>
      <p>Each per-camera assignment is a linear assignment problem (LAP), normally solved by the Hungarian algorithm. This theme studies CNN-, GNN-, and GLAN-based neural solvers, with a cost-matrix embedding scheme that lets them handle inputs of varying size, while the GLMB filter keeps the overall estimate principled.</p>
      <p>GLAN gives the best solver accuracy among the three. Inside a GLMB tracker it reaches estimation accuracy close to the Hungarian reference and comparable to recent deep learning trackers on WILDTRACK.</p>
      <div class="refs">Vu, Quynh, Son, <a href="{{ 'assets/pdf/2026_ICCAIS.pdf' | relative_url }}">ICCAIS (2026)</a>; Blog: <a href="{% post_url 2026-11-19-DL-LAP %}">DL-based LAP</a>.</div>
    </div>
    <div class="fig-card">
      <img class="figimg" src="{{ 'assets/img/MOT/mot_card_lap.webp' | relative_url }}" alt="Assignment cost matrices, the multi-sensor GLMB filter and the neural LAP solver pipeline">
      <div class="fig-cap">Cost matrices mapped to assignments by a neural solver inside the GLMB tracker.</div>
    </div>
  </div>

  <!-- THEME 04 -->
  <div class="sol flip">
    <div class="sol-copy">
      <div class="sol-index"><b>04</b> Next directions</div>
      <h3>Heterogeneous and distributed sensing</h3>
      <span class="en">Multi-modal fusion · Distributed tracking · Real-time</span>
      <p>The same labeled multi-object filter can take measurements from very different sensors. A next step for the project is to extend the multi-view ideas beyond cameras, so that radars, lidars, sonars, and bearing-only sensors can be fused in one tracker.</p>
      <p>Alongside this, the project looks at sensor networks that change over time and at spreading the tracking work across networked nodes, so that the filter keeps running in real time as the number of sensors and objects grows.</p>
      <div class="refs">Ongoing direction.</div>
    </div>
    <div class="fig-card">
      <img class="figimg" src="{{ 'assets/img/MOT/mot_card_next.webp' | relative_url }}" alt="Many sensor types feeding one labeled multi-object filter">
      <div class="fig-cap">Many sensor types, one labeled multi-object filter.</div>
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

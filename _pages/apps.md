---
layout: page
permalink: /apps/
title: Apps
heading: Ghost Projects
description: Free apps I build and share.
nav: true
nav_order: 5
nav_new: true
---

<div class="teach-grid apps-grid">
  {% for app in site.data.apps %}
  <div class="teach-card app-card">
    <a class="teach-card-head app-link" href="{{ app.url }}">
      <img class="app-icon" src="{{ app.icon | relative_url }}" alt="" width="48" height="48" loading="lazy">
      <div>
        <h3 class="teach-card-title">{{ app.name }}</h3>
        <p class="teach-card-for">{{ app.description }}</p>
      </div>
    </a>
    <div class="teach-actions">
      <a class="teach-btn teach-btn-dl" href="{{ app.url }}"><i class="ti ti-external-link"></i> Open</a>
      {% if app.repo %}<span class="teach-sep"> · </span><a class="teach-btn" href="{{ app.repo }}"><i class="ti ti-brand-github"></i> GitHub</a>{% endif %}
    </div>
  </div>
  {% endfor %}
</div>

<figure class="apps-digging" aria-hidden="true">
  <img class="apps-digging-img apps-digging-light" src="{{ '/assets/img/apps/digging-light.gif' | relative_url }}" alt="" width="480" height="180" loading="lazy" data-no-webp>
  <img class="apps-digging-img apps-digging-dark" src="{{ '/assets/img/apps/digging-dark.gif' | relative_url }}" alt="" width="480" height="180" loading="lazy" data-no-webp>
</figure>

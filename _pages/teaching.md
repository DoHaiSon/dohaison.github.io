---
layout: page
permalink: /teaching/
title: Teaching
description: Materials for courses own taught.
nav_order: 4
nav: true
---

{% assign t = site.data.teaching %}

<section class="teach-section">
  <h2 class="teach-heading"><i class="ti ti-file-text"></i> Thesis and slide templates</h2>
  <p class="teach-intro">{{ t.templates_intro }}</p>
  <div class="teach-grid">
    {% for tpl in t.templates %}
    <div class="teach-card">
      <div class="teach-card-head">
        <span class="teach-icon"><i class="ti {{ tpl.icon }}"></i></span>
        <div>
          <h3 class="teach-card-title">{{ tpl.title }}</h3>
          <p class="teach-card-for">{{ tpl.for }}</p>
        </div>
      </div>
      <div class="teach-actions">
        <a class="teach-btn" href="{{ tpl.repo }}"><i class="ti ti-brand-github"></i> GitHub</a>{% for d in tpl.downloads %}<span class="teach-sep"> · </span><a class="teach-btn teach-btn-dl" href="{{ d.url }}"><i class="ti ti-download"></i> {{ d.label }}</a>{% endfor %}
      </div>
    </div>
    {% endfor %}
  </div>
</section>

<section class="teach-section">
  <h2 class="teach-heading"><i class="ti ti-chalkboard"></i> Courses</h2>
  {% for place in t.courses %}
  <div class="teach-place">
    <h3 class="teach-inst">{{ place.institution }}</h3>
    {% if place.school %}<p class="teach-school">{{ place.school }}</p>{% endif %}
    <ul class="teach-list">
      {% for c in place.items %}
      <li class="teach-course">
        <span class="teach-term">{{ c.term }}</span><span class="teach-sep"> · </span><span class="teach-main"><span class="teach-code">{{ c.code }}</span> <span class="teach-name">{{ c.name }}</span></span><span class="teach-sep"> · </span><span class="teach-role">{{ c.role }}</span>
      </li>
      {% endfor %}
    </ul>
  </div>
  {% endfor %}
</section>

<section class="teach-section">
  <h2 class="teach-heading"><i class="ti ti-users"></i> Alumni</h2>
  {% for grp in t.alumni %}
  <div class="teach-place">
    <h3 class="teach-inst">{{ grp.group }}</h3>
    <ul class="alumni-list">
      {% for a in grp.people %}
      <li class="alumni-item">
        <span class="teach-icon alumni-icon"><i class="ti ti-user"></i></span><span class="alumni-name">{{ a.name }}</span><span class="teach-sep"> · </span><span class="alumni-meta">{{ a.place }}, {{ a.year }}</span>
      </li>
      {% endfor %}
    </ul>
  </div>
  {% endfor %}
</section>

---
layout: page
permalink: /publications/
title: Publications
description:
nav: true
nav_order: 3
sortby: true        # true: Sort by types | false: Sort by years
sort_toggle: true   # show the "By type / By year" switch (needs sortby: true)
years: [2026, 2025, 2024, 2023, 2022, 2021, 2020, 2019]
sections:
  - bibquery: "@preprint"
    text: "Preprint articles"
  - bibquery: "@article"
    text: "Journal articles"
  - bibquery: "@book|@incollection"
    text: "Books and Book chapters"
  - bibquery: "@inproceedings"
    text: "Conference and Workshop articles"
  - bibquery: "@misc|@thesis"
    text: "Thesis"
---
<!-- _pages/publications.md -->

<!-- Bibsearch Feature -->

<div class="publications">
<div class="pub-toolbar">
    <a href="https://scholar.google.com/citations?user=8LqmCjAAAAAJ"><b>Google Scholar Profile</b></a>
{%- if page.sortby and page.sort_toggle %}
    <div class="pub-sort">
      <span class="pub-sort-label">Sort</span>
      <div class="lg-segmented" role="group" aria-label="Sort publications">
        <a role="button" tabindex="0" data-sort="type" class="is-active" aria-pressed="true"><i class="ti ti-category"></i>By type</a>
        <a role="button" tabindex="0" data-sort="year" aria-pressed="false"><i class="ti ti-calendar"></i>By year</a>
      </div>
    </div>
{%- endif %}
</div>

{% include bib_search.liquid %}

<div class="publications" id="pub-by-type">

{%- if page.sortby -%}
    {%- for section in page.sections %}
        <a id="{{section.text}}"></a>
        <p class="bibtitle">{{section.text}}</p>
        {%- for y in page.years %}

            {%- comment -%}  Count bibliography in actual section and year {%- endcomment -%}
            {%- capture citecount -%}
            {%- bibliography_count -f {{site.scholar.bibliography}} -q {{section.bibquery}}[year={{y}}] -%}
            {%- endcapture -%}

            {%- comment -%} If exist bibliography in actual section and year, print {%- endcomment -%}
            {%- if citecount !="0" %}

            {% bibliography -f {{site.scholar.bibliography}} -q {{section.bibquery}}[year={{y}}] %}

            {%- endif -%}

        {%- endfor %}

    {%- endfor %}

{%- else -%}

    {% bibliography -f {{ site.scholar.bibliography }} %}

{%- endif -%}

</div>

{%- if page.sortby and page.sort_toggle %}
<div class="publications" id="pub-by-year" hidden></div>
<script src="{{ '/assets/js/pub-sort.js' | relative_url | bust_file_cache }}"></script>
{%- endif %}


</div>
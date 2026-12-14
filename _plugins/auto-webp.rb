# Plain images in posts and pages get the same small WebP copies that
# {% include figure.liquid %} uses, so a new post needs no manual step.
#
# A Markdown image such as ![Model](/assets/img/MOT/model.png) or an <img> tag that points at a
# picture under one of imagemagick.input_directories is wrapped in a <picture> element whose
# <source> lists the -480/-800/-1400.webp copies that jekyll-imagemagick writes during the build.
# Browsers pick the smallest copy that fills the space and keep the original as the fallback.
#
# Turn it off with `auto_webp: false` in _config.yml, or skip one image with `data-no-webp`.

require 'uri'

module AutoWebp
  IMG_TAG = /<img\b[^>]*>/i
  PICTURE = %r{(<picture\b.*?</picture>)}im

  def self.enabled?(site)
    cfg = site.config['imagemagick'] || {}
    cfg['enabled'] && site.config['auto_webp'] != false && !Array(cfg['widths']).empty?
  end

  def self.rewrite(html, site)
    cfg = site.config['imagemagick']
    opts = {
      widths: Array(cfg['widths']),
      dirs: Array(cfg['input_directories']).map { |d| d.to_s.sub(%r{\A/}, '').sub(%r{/?\z}, '/') },
      formats: Array(cfg['input_formats']).map { |f| f.to_s.downcase },
      baseurl: site.config['baseurl'].to_s.sub(%r{/\z}, ''),
      url: site.config['url'].to_s.sub(%r{/\z}, ''),
      sizes: "(min-width: #{site.config['max_width'] || '1000px'}) #{site.config['max_width'] || '1000px'}, 95vw",
      source: site.source
    }
    # Images already inside a <picture> (figure.liquid, bib thumbnails) are left as they are.
    # The first image keeps loading at once: it is often the largest thing on the first screen.
    seen = 0
    html.split(PICTURE).each_with_index.map do |part, i|
      next part if i.odd?

      part.gsub(IMG_TAG) do |tag|
        seen += 1
        wrap(tag, opts, seen > 1)
      end
    end.join
  end

  def self.wrap(tag, opts, lazy)
    return tag if tag =~ /\sdata-no-webp\b/i

    src = tag[/\ssrc\s*=\s*"([^"]+)"/i, 1] || tag[/\ssrc\s*=\s*'([^']+)'/i, 1]
    return tag unless src

    path = src.split(/[?#]/).first.to_s
    path = path.delete_prefix(opts[:url]) unless opts[:url].empty?
    return tag if path =~ %r{\A[a-z]+:|\A//}i # another site

    path = path.delete_prefix(opts[:baseurl]) unless opts[:baseurl].empty?
    rel = path.sub(%r{\A/}, '')
    ext = File.extname(rel)
    return tag unless opts[:formats].include?(ext.downcase)
    return tag unless opts[:dirs].any? { |d| rel.start_with?(d) }

    file = URI::DEFAULT_PARSER.unescape(rel)
    return tag unless File.file?(File.join(opts[:source], file))

    stem = "#{opts[:baseurl]}/#{rel.delete_suffix(ext)}"
    srcset = opts[:widths].map { |w| "#{stem}-#{w}.webp #{w}w" }.join(', ')
    img = tag.dup
    img = img.sub(/<img\b/i, '<img loading="lazy"') if lazy && img !~ /\sloading\s*=/i
    img = img.sub(/<img\b/i, '<img decoding="async"') unless img =~ /\sdecoding\s*=/i
    %(<picture><source srcset="#{srcset}" sizes="#{opts[:sizes]}" type="image/webp">#{img}</picture>)
  end
end

Jekyll::Hooks.register [:documents, :pages], :post_convert do |item|
  next unless item.output_ext == '.html' && item.content
  next unless AutoWebp.enabled?(item.site)

  item.content = AutoWebp.rewrite(item.content, item.site)
end

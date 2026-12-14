require 'json'
require 'net/http'
require 'nokogiri'
require 'open-uri'
require 'uri'

module Jekyll
  class GoogleScholarCitationCounts
    PAGE_SIZE = 100

    attr_reader :missing

    # Citation counts are optional: when they cannot be fetched, the build
    # goes on and every badge shows N/A instead of failing the whole site.
    def initialize(scholar_id, api_key)
      @scholar_id = scholar_id
      @api_key = api_key
      @counts = {}
      @missing = []
      @failed = false
      if scholar_id.to_s.empty?
        give_up('scholar_citations_userid (or scholar_userid) is missing in _config.yml')
        return
      end
      if api_key.to_s.empty?
        Jekyll.logger.warn 'Google Scholar:', 'SERPAPI_KEY is not set; trying Google Scholar directly'
        fetch_scholar
      else
        fetch_all
      end
    rescue Jekyll::Errors::FatalException => e
      give_up(e.message.delete_prefix('Google Scholar: '))
    rescue StandardError => e
      give_up("request failed (#{e.class})")
    end

    def failed?
      @failed
    end

    def count(scholar_id, article_id)
      return 'N/A' if @failed

      unless scholar_id == @scholar_id && @counts.key?(article_id)
        @missing << article_id.to_s unless @missing.include?(article_id.to_s)
        return 'N/A'
      end

      @counts[article_id].to_s
    end

    private

    def give_up(reason)
      @failed = true
      @counts = {}
      Jekyll.logger.warn 'Google Scholar:', "#{reason}. Citation badges will show N/A."
    end

    def fetch_scholar
      start = 0
      loop do
        uri = URI('https://scholar.google.com/citations')
        uri.query = URI.encode_www_form(user: @scholar_id, hl: 'en', cstart: start, pagesize: PAGE_SIZE)
        document = URI.open(uri, 'User-Agent' => "Ruby/#{RUBY_VERSION}", open_timeout: 10, read_timeout: 60) do |response|
          Nokogiri::HTML(response)
        end
        table = document.at_css('#gsc_a_t')
        more = document.at_css('#gsc_bpf_more')
        unless document.at_css('#gsc_prf_in') && table && more
          raise Jekyll::Errors::FatalException, 'Google Scholar: profile unavailable or verification required; configure SERPAPI_KEY'
        end

        rows = table.css('tr.gsc_a_tr')
        rows.each do |row|
          article_link = row.at_css('a.gsc_a_at')
          cited_by = row.at_css('td.gsc_a_c a.gsc_a_ac')
          unless article_link && cited_by
            raise Jekyll::Errors::FatalException, 'Google Scholar: invalid article markup'
          end
          article_uri = URI.parse(article_link['href'].to_s)
          id = URI.decode_www_form(article_uri.query.to_s).to_h['citation_for_view']
          value = cited_by.text.strip
          valid_count = value.match?(/\A\d{1,3}(?:,\d{3})*\z|\A\d+\z/) ||
                        (value.empty? && cited_by['href'].to_s.empty?)
          unless id&.start_with?("#{@scholar_id}:") && valid_count
            raise Jekyll::Errors::FatalException, 'Google Scholar: invalid article ID or citation count'
          end
          article_id = id.delete_prefix("#{@scholar_id}:")
          if article_id.empty? || @counts.key?(article_id)
            raise Jekyll::Errors::FatalException, 'Google Scholar: duplicate or empty article ID'
          end
          @counts[article_id] = value.empty? ? 0 : value.delete(',').to_i
        end

        break if more['disabled']
        raise Jekyll::Errors::FatalException, 'Google Scholar: pagination returned no articles' if rows.empty?

        start += rows.length
      end
    rescue OpenURI::HTTPError => e
      raise Jekyll::Errors::FatalException, "Google Scholar: profile request failed (#{e.io.status.first})"
    rescue IOError, SystemCallError, SocketError, Timeout::Error, OpenSSL::SSL::SSLError => e
      raise Jekyll::Errors::FatalException, "Google Scholar: profile request failed (#{e.class})"
    rescue URI::InvalidURIError, ArgumentError
      raise Jekyll::Errors::FatalException, 'Google Scholar: invalid article URL'
    end

    def fetch_all
      start = 0
      loop do
        data = fetch_page(start)
        articles = data['articles']
        unless articles.is_a?(Array)
          raise Jekyll::Errors::FatalException, 'Google Scholar: SerpApi response has no articles list'
        end

        articles.each do |article|
          id = article.is_a?(Hash) && article['citation_id']
          count = citation_count(article.is_a?(Hash) ? article['cited_by'] : nil)
          # An article SerpApi can't describe is skipped; its badge shows N/A.
          next unless id.is_a?(String) && id.start_with?("#{@scholar_id}:") && count

          article_id = id.delete_prefix("#{@scholar_id}:")
          next if article_id.empty? || @counts.key?(article_id)

          @counts[article_id] = count
        end

        pagination = data['serpapi_pagination']
        break if pagination.nil? || (pagination.is_a?(Hash) && !pagination.key?('next'))

        unless pagination.is_a?(Hash) && pagination['next'].is_a?(String)
          raise Jekyll::Errors::FatalException, 'Google Scholar: invalid SerpApi pagination'
        end
        next_uri = URI.parse(pagination['next'])
        next_start = URI.decode_www_form(next_uri.query.to_s).to_h['start']
        unless next_start&.match?(/\A\d+\z/) && next_start.to_i > start
          raise Jekyll::Errors::FatalException, 'Google Scholar: invalid SerpApi pagination offset'
        end
        start = next_start.to_i
      end
    rescue URI::InvalidURIError, ArgumentError
      raise Jekyll::Errors::FatalException, 'Google Scholar: invalid SerpApi pagination URL'
    end

    # SerpApi leaves out cited_by, or its value, for an article with no citations yet.
    def citation_count(cited_by)
      return 0 if cited_by.nil?
      return nil unless cited_by.is_a?(Hash)

      value = cited_by['value']
      return 0 if value.nil?
      return value if value.is_a?(Integer) && value >= 0
      return value.delete(',').to_i if value.is_a?(String) && value.match?(/\A\d[\d,]*\z/)

      nil
    end

    def fetch_page(start)
      uri = URI('https://serpapi.com/search.json')
      uri.query = URI.encode_www_form(
        engine: 'google_scholar_author', author_id: @scholar_id, hl: 'en',
        num: PAGE_SIZE, start: start, no_cache: 'true', api_key: @api_key
      )
      response = Net::HTTP.start(uri.host, uri.port, use_ssl: true, open_timeout: 10, read_timeout: 60) do |http|
        http.request(Net::HTTP::Get.new(uri))
      end
      unless response.is_a?(Net::HTTPSuccess)
        raise Jekyll::Errors::FatalException, "Google Scholar: SerpApi request failed (HTTP #{response.code})"
      end

      data = JSON.parse(response.body)
      unless data.is_a?(Hash) && !data.key?('error')
        raise Jekyll::Errors::FatalException, 'Google Scholar: SerpApi returned an error; check your key and quota'
      end
      data
    rescue JSON::ParserError
      raise Jekyll::Errors::FatalException, 'Google Scholar: SerpApi returned invalid JSON'
    rescue IOError, SystemCallError, SocketError, Timeout::Error, OpenSSL::SSL::SSLError => e
      raise Jekyll::Errors::FatalException, "Google Scholar: SerpApi request failed (#{e.class})"
    end
  end

  class GoogleScholarCitationsTag < Liquid::Tag
    def initialize(tag_name, params, tokens)
      super
      @scholar_id, @article_id = params.split.map(&:strip)
    end

    def render(context)
      return 'N/A' unless Jekyll.env == 'production'

      counts = context.registers[:site].config['google_scholar_citation_counts']
      return 'N/A' unless counts

      counts.count(context[@scholar_id], context[@article_id])
    end
  end
end

Jekyll::Hooks.register :site, :after_init do |site|
  if Jekyll.env == 'production' && site.config.dig('enable_publication_badges', 'google_scholar')
    site.config['google_scholar_citation_counts'] =
      Jekyll::GoogleScholarCitationCounts.new((site.config['scholar_citations_userid'] || site.config['scholar_userid']), ENV['SERPAPI_KEY'])
  end
end

Jekyll::Hooks.register :site, :post_render do |site|
  counts = site.config['google_scholar_citation_counts']
  if counts && !counts.failed? && !counts.missing.empty?
    Jekyll.logger.warn 'Google Scholar:', "articles not found in the profile (badges show N/A): #{counts.missing.join(', ')}"
  end
end

Liquid::Template.register_tag('google_scholar_citations', Jekyll::GoogleScholarCitationsTag)

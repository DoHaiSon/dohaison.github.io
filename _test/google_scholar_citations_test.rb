require 'minitest/autorun'
require 'stringio'
require 'tmpdir'
require 'jekyll'
require_relative '../_plugins/google-scholar-citations'

class GoogleScholarCitationsTest < Minitest::Test
  def setup
    @old_env = ENV['JEKYLL_ENV']
    @old_key = ENV['SERPAPI_KEY']
    ENV['JEKYLL_ENV'] = 'production'
    ENV['SERPAPI_KEY'] = 'test-key'
  end

  def teardown
    ENV['JEKYLL_ENV'] = @old_env
    ENV['SERPAPI_KEY'] = @old_key
  end

  def with_responses(pages)
    requests = []
    http = Object.new
    http.define_singleton_method(:request) do |request|
      requests << URI.decode_www_form(URI(request.path).query).to_h
      response = Net::HTTPOK.new('1.1', '200', 'OK')
      response.body = JSON.generate(pages.fetch(requests.length - 1))
      response.instance_variable_set(:@read, true)
      response
    end
    original = Net::HTTP.method(:start)
    Net::HTTP.define_singleton_method(:start) { |_host, _port, **_options, &block| block.call(http) }
    yield requests
  ensure
    Net::HTTP.define_singleton_method(:start, original) if original
  end

  def article(id, count)
    { 'citation_id' => "author:#{id}", 'cited_by' => { 'value' => count } }
  end

  def build_site(body)
    Dir.mktmpdir do |dir|
      File.write(File.join(dir, 'index.html'), "---\n---\n#{body}")
      config = Jekyll.configuration(
        'source' => dir, 'destination' => File.join(dir, '_site'),
        'plugins' => [], 'scholar_userid' => 'author',
        'enable_publication_badges' => { 'google_scholar' => true },
        'quiet' => true
      )
      site = Jekyll::Site.new(config)
      site.process
      File.read(File.join(dir, '_site', 'index.html'))
    end
  end

  def test_build_fetches_fresh_counts_and_paginates
    pages = [
      { 'articles' => [article('first', 1234)], 'serpapi_pagination' => { 'next' => 'https://serpapi.com/search.json?start=100' } },
      { 'articles' => [article('second', 0)] }
    ]
    with_responses(pages) do |requests|
      output = build_site("{% assign article = 'first' %}{% google_scholar_citations site.scholar_userid article %} " \
                          "{% assign article = 'second' %}{% google_scholar_citations site.scholar_userid article %}")
      assert_equal '1234 0', output.strip
      assert_equal %w[0 100], requests.map { |request| request['start'] }
      assert requests.all? { |request| request['no_cache'] == 'true' && request['num'] == '100' }
    end
  end

  def test_build_fails_for_unknown_article
    with_responses([{ 'articles' => [article('first', 10)] }]) do
      error = assert_raises(Jekyll::Errors::FatalException) do
        build_site("{% assign article = 'missing' %}{% google_scholar_citations site.scholar_userid article %}")
      end
      assert_includes error.message, 'missing'
    end
  end

  def test_missing_count_does_not_become_zero
    with_responses([{ 'articles' => [{ 'citation_id' => 'author:first' }] }]) do
      assert_raises(Jekyll::Errors::FatalException) { Jekyll::GoogleScholarCitationCounts.new('author', 'test-key') }
    end
  end

  def test_direct_scholar_profile_including_zero_citations
    ENV.delete('SERPAPI_KEY')
    html = <<~HTML
      <div id="gsc_prf_in">Author</div>
      <table id="gsc_a_t">
        <tr class="gsc_a_tr"><td><a class="gsc_a_at" href="/citations?citation_for_view=author:first">First</a></td><td class="gsc_a_c"><a class="gsc_a_ac" href="/scholar">1,234</a><span>*</span></td></tr>
        <tr class="gsc_a_tr"><td><a class="gsc_a_at" href="/citations?citation_for_view=author:second">Second</a></td><td class="gsc_a_c"><a class="gsc_a_ac" href=""></a></td></tr>
      </table>
      <button id="gsc_bpf_more" disabled>Show more</button>
    HTML
    original = URI.method(:open)
    URI.define_singleton_method(:open) { |_uri, *_args, **_options, &block| block.call(StringIO.new(html)) }
    output = build_site("{% assign article = 'first' %}{% google_scholar_citations site.scholar_userid article %} " \
                        "{% assign article = 'second' %}{% google_scholar_citations site.scholar_userid article %}")
    assert_equal '1234 0', output.strip
  ensure
    URI.define_singleton_method(:open, original) if original
  end

  def test_direct_scholar_verification_stops_build
    ENV.delete('SERPAPI_KEY')
    original = URI.method(:open)
    URI.define_singleton_method(:open) { |_uri, *_args, **_options, &block| block.call(StringIO.new('<title>Verifying...</title>')) }
    error = assert_raises(Jekyll::Errors::FatalException) { build_site('test') }
    assert_includes error.message, 'verification required'
  ensure
    URI.define_singleton_method(:open, original) if original
  end

  def test_http_failure_stops_build_without_exposing_key
    response = Net::HTTPUnauthorized.new('1.1', '401', 'Unauthorized')
    http = Object.new
    http.define_singleton_method(:request) { |_request| response }
    original = Net::HTTP.method(:start)
    Net::HTTP.define_singleton_method(:start) { |_host, _port, **_options, &block| block.call(http) }
    error = assert_raises(Jekyll::Errors::FatalException) { build_site('test') }
    assert_includes error.message, 'HTTP 401'
    refute_includes error.message, ENV['SERPAPI_KEY']
  ensure
    Net::HTTP.define_singleton_method(:start, original) if original
  end

  def test_development_build_does_not_require_key
    ENV['JEKYLL_ENV'] = 'development'
    ENV.delete('SERPAPI_KEY')
    output = build_site("{% assign article = 'first' %}{% google_scholar_citations site.scholar_userid article %}")
    assert_equal 'N/A', output.strip
  end
end
require 'minitest/autorun'
require 'fileutils'
require 'open3'
require 'tmpdir'

class DeployTest < Minitest::Test
  def git(dir, *args)
    output, status = Open3.capture2e('git', '-C', dir, *args)
    raise output unless status.success?
    output.strip
  end

  def with_repository
    Dir.mktmpdir do |dir|
      git(dir, 'init', '-q', '-b', 'source')
      git(dir, 'config', 'user.name', 'Test')
      git(dir, 'config', 'user.email', 'test@example.com')
      FileUtils.mkdir_p(File.join(dir, 'bin'))
      FileUtils.cp(File.expand_path('../bin/deploy', __dir__), File.join(dir, 'bin/deploy'))
      File.write(File.join(dir, '.gitignore'), "_site/\nignored.txt\n")
      File.write(File.join(dir, 'ignored.txt'), 'preserve me')
      git(dir, 'add', '.')
      git(dir, 'commit', '-qm', 'source')

      tools = File.join(dir, 'tools')
      FileUtils.mkdir_p(tools)
      File.write(File.join(tools, 'bundle'), "#!/bin/sh\n[ -z \"$FAIL_BUILD\" ] || exit 1\nmkdir -p _site\nprintf 'site' > _site/index.html\n")
      File.write(File.join(tools, 'purgecss'), "#!/bin/sh\nexit 0\n")
      FileUtils.chmod(0o755, [File.join(tools, 'bundle'), File.join(tools, 'purgecss')])
      File.write(File.join(dir, '.gitignore'), "_site/\nignored.txt\ntools/\n")
      git(dir, 'add', '.gitignore')
      git(dir, 'commit', '-qm', 'ignore tools')
      yield dir, tools
    end
  end

  def run_deploy(dir, tools, extra_env = {})
    env = { 'PATH' => "#{tools}:#{ENV.fetch('PATH')}" }.merge(extra_env)
    Open3.capture3(env, 'bash', 'bin/deploy', '-s', 'source', '--no-push', chdir: dir, stdin_data: "y\n")
  end

  def test_deploy_preserves_source_and_ignored_files
    with_repository do |dir, tools|
      stdout, stderr, status = run_deploy(dir, tools)
      assert status.success?, "#{stdout}\n#{stderr}"
      assert_equal 'source', git(dir, 'branch', '--show-current')
      assert_equal 'site', git(dir, 'show', 'gh-pages:index.html')
      assert_equal '', git(dir, 'show', 'gh-pages:.nojekyll')
      assert_equal 'preserve me', File.read(File.join(dir, 'ignored.txt'))
      assert File.exist?(File.join(dir, 'bin/deploy'))
    end
  end

  def test_failed_build_does_not_replace_deployment_branch
    with_repository do |dir, tools|
      git(dir, 'branch', 'gh-pages')
      before = git(dir, 'rev-parse', 'gh-pages')
      _stdout, _stderr, status = run_deploy(dir, tools, 'FAIL_BUILD' => '1')
      refute status.success?
      assert_equal before, git(dir, 'rev-parse', 'gh-pages')
      assert_equal 'source', git(dir, 'branch', '--show-current')
    end
  end
end

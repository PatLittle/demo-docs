require 'tmpdir'
require 'fileutils'
require 'open3'
require 'rbconfig'

validator = File.expand_path('validate-content.rb', __dir__)
# Exercise the validator on actual YAML: quoted scalars stay strings, while
# Decap's unquoted ISO timestamps become Time objects (with their UTC offset).
cases = [
  ['quoted timestamps', '"2026-12-31T23:59:00-05:00"', '"2027-01-01T00:01:00-05:00"', true],
  ['Decap timestamps', '2026-12-31T23:59:00-05:00', '2027-01-01T00:01:00-05:00', true],
  ['mixed scalar types', '2026-12-31T23:59:00-05:00', '"2027-01-01T00:01:00-05:00"', true],
  ['UTC and offset', '2026-12-31T23:59:00-05:00', '2027-01-01T05:01:00Z', true],
  ['reversed dates', '2027-01-01T00:01:00-05:00', '2026-12-31T23:59:00-05:00', false],
  ['equal dates', '2026-12-31T23:59:00-05:00', '2026-12-31T23:59:00-05:00', false],
  ['invalid timestamp', 'not-a-timestamp', '2027-01-01T00:01:00-05:00', false],
  ['UTC ordering across offsets', '2027-01-01T00:00:00-05:00', '2027-01-01T04:59:00Z', false]
]
Dir.mktmpdir('demo-docs-event-validation') do |root|
  cases.each do |name, starts_at, ends_at, expected|
    %w[en fr].each do |lang|
      directory = File.join(root, 'content', lang, 'events')
      FileUtils.mkdir_p(directory)
      File.write(File.join(directory, 'nye.md'), <<~MARKDOWN)
        ---
        layout: event
        lang: #{lang}
        translation_key: nye
        title: New Year
        updated: 2026-12-02
        starts_at: #{starts_at}
        ends_at: #{ends_at}
        timezone: America/Toronto
        location: Earth
        ---
        Event content.
      MARKDOWN
    end
    stdout, stderr, status = Open3.capture3(RbConfig.ruby, validator, chdir: root)
    abort "#{name}: expected success=#{expected}\n#{stdout}#{stderr}" unless status.success? == expected
    if !expected && !name.include?('invalid timestamp')
      abort "#{name}: wrong failure reason\n#{stderr}" unless stderr.include?('event ends before it starts')
    end
  end
end
puts "Passed #{cases.size} event timestamp validation cases."

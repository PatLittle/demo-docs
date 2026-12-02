require 'yaml'
require 'date'
require 'time'
pairs = Hash.new { |h,k| h[k] = [] }
errors = []
Dir.glob('content/{en,fr}/**/*.md').each do |path|
  raw = File.read(path)
  begin
    data = YAML.safe_load(raw.split(/^---\s*$\n?/)[1], permitted_classes: [Date, Time])
    %w[title lang translation_key layout].each { |key| errors << "#{path}: missing #{key}" if data[key].to_s.empty? }
    errors << "#{path}: language does not match directory" unless data['lang'] == path.split('/')[1]
    errors << "#{path}: unknown layout" unless %w[basic section documentation event].include?(data['layout'])
    Date.iso8601(data.fetch('updated', '2026-12-02').to_s)
    if data['layout'] == 'section'
      errors << "#{path}: section needs child_section" unless data['child_section']
    elsif data['layout'] == 'documentation'
      errors << "#{path}: documentation needs section and nav_order" unless data['section'] && data['nav_order'].is_a?(Integer)
    elsif data['layout'] == 'event'
      %w[starts_at ends_at timezone location].each { |key| errors << "#{path}: event needs #{key}" if data[key].to_s.empty? }
      start = data['starts_at'].is_a?(Time) ? data['starts_at'] : Time.iso8601(data['starts_at'].to_s)
      finish = data['ends_at'].is_a?(Time) ? data['ends_at'] : Time.iso8601(data['ends_at'].to_s)
      errors << "#{path}: event ends before it starts" unless finish > start
    end
    pairs[data['translation_key']] << [path, data]
  rescue StandardError => error
    errors << "#{path}: #{error.message}"
  end
end
pairs.each do |key, pages|
  unless pages.map { |_, d| d['lang'] }.sort == %w[en fr]
    errors << "#{key}: must identify exactly one English and one French page"
  end
end
abort errors.join("\n") unless errors.empty?
puts "Validated #{pairs.size} bilingual content pairs and their front matter."

require 'jekyll'
require_relative '../_plugins/guide_toc'

class TocHarness
  include GuideToc
  def initialize
    @context = Struct.new(:registers).new({ site: Jekyll::Site.new(Jekyll.configuration('quiet' => true)) })
  end
end
harness = TocHarness.new

def check(condition, message)
  abort message unless condition
end

# Follow source TOC links, preserve their labels, and respect nested list structure.
markdown = <<~MARKDOWN
  ## On this page

  - [Publish **data**](#publish)
  - [Account](#account)

  <a id="publish"></a>

  ## Publishing

  In this section

  - [CSV](#csv)
    - [Validation](#valid)
  - [PDF](#pdf)

  ### CSV

  A paragraph.

  ### Account

  - An unrelated list must not become navigation.
MARKDOWN
items = harness.guide_toc(markdown)
check(items.map { |i| i['href'] } == ['#publish', '#account'], 'Lost top-level TOC links')
check(items.first['title'] == 'Publish data', 'Inline formatting leaked into the label')
check(items.first['children'].map { |i| i['href'] } == ['#csv', '#pdf'], 'Section TOC was not attached to its parent')
check(items.first['children'].first['children'].first['href'] == '#valid', 'Nested subsection was lost')
check(items.last['children'].empty?, 'Unrelated list became navigation')
check(harness.guide_toc("## No table of contents\n\n- [Link](#link)").empty?, 'Missing TOC should use a plain chapter link')

french = markdown.sub('On this page', 'Sur cette page').sub('In this section', 'Dans cette section')
check(harness.guide_toc(french) == items, 'French TOCs did not produce the same structure')

# Actual imported sources include two top-level sections per chapter and deep TOCs.
%w[en fr].each do |lang|
  raw = File.read("content/#{lang}/guide/upload-data.md").split(/^---\s*$\n?/, 3).last
  items = harness.guide_toc(raw)
  check(items.size == 2 && items.all? { |i| !i['children'].empty? }, "#{lang}: actual guide section TOCs are incomplete")
end
puts 'Passed TOC extraction checks: nested sections, inline labels, EN/FR, missing TOC and actual guides.'

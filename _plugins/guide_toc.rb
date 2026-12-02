require 'nokogiri'

# Read the TOCs already maintained in each Markdown chapter, including section TOCs.
# No separate navigation file is needed when editors add or rename a section.
module GuideToc
  def guide_toc(markdown)
    site = @context.registers[:site]
    converter = site.find_converter_instance(Jekyll::Converters::Markdown)
    fragment = Nokogiri::HTML.fragment(converter.convert(markdown.to_s))
    heading = fragment.css('h2').find { |node| ['On this page', 'Sur cette page'].include?(node.text.strip) }
    list = heading&.next_element
    return [] unless list&.name == 'ul'
    toc_items(list, fragment, [])
  end

  private

  def section_toc(fragment, href)
    target = fragment.css('[id]').find { |node| node['id'] == href.delete_prefix('#') }
    return unless target
    node = target.name.match?(/^h[2-6]$/) ? target : target.parent
    # Imported explicit anchors may be wrapped in a paragraph before the heading.
    node = node.next_element unless node.name.match?(/^h[2-6]$/)
    return unless node&.name&.match?(/^h[2-6]$/)
    level = node.name[1].to_i
    node = node.next_element
    while node
      break if node.name.match?(/^h[2-6]$/) && node.name[1].to_i <= level
      if ['In this section', 'Dans cette section'].include?(node.text.strip)
        list = node.next_element
        return list if list&.name == 'ul'
      end
      node = node.next_element
    end
    nil
  end

  def toc_items(list, fragment, ancestors)
    list.xpath('./li').filter_map do |li|
      link = li.at_xpath('./a') || li.at_xpath('./p/a')
      next unless link && link['href']&.start_with?('#')
      href = link['href']
      next if ancestors.include?(href)
      children_list = li.at_xpath('./ul') || section_toc(fragment, href)
      {
        'title' => link.text.strip,
        'href' => href,
        'children' => children_list ? toc_items(children_list, fragment, ancestors + [href]) : []
      }
    end
  end
end
Liquid::Template.register_filter(GuideToc)

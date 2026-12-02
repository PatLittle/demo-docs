# Keep public URLs independent of the CMS source folder.
module DemoDocs
  class ContentUrls < Jekyll::Generator
    safe true
    priority :highest
    def generate(site)
      site.pages.each do |page|
        next unless page.path.start_with?('content/en/', 'content/fr/')
        relative = page.path.delete_prefix('content/').sub(/\.md$/, '')
        page.data['permalink'] = '/' + relative.sub(/(?:^|\/)index$/, '') + '/'
        page.data['permalink'].gsub!(%r{/+}, '/')
      end
    end
  end
end

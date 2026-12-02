Jekyll::Hooks.register :pages, :post_render do |page|
  next unless page.path.start_with?('content/') && page.output_ext == '.html'
  prefix = page.site.baseurl.to_s
  next if prefix.empty?
  page.output.gsub!(/(src=["'])\/assets\/images\//, '\1' + prefix + '/assets/images/')
end

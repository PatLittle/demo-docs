require 'jekyll'

origin = ENV['DEPLOY_PRIME_URL'] || ENV['URL'] || 'https://patlittle-demo-docs.netlify.app'
abort 'Content validation failed' unless system('ruby', 'scripts/validate-content.rb')
abort 'CMS validation failed' unless system('node', 'scripts/test-cms.cjs')
config = Jekyll.configuration('config' => ['_config.yml', '_config_netlify.yml'], 'url' => origin)
Jekyll::Site.new(config).process
abort 'Built site validation failed' unless system('python', 'scripts/validate-site.py', '--baseurl', '', '--origin', origin)

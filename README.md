# Bilingual publishing guide demo / Démonstration de guide bilingue

[Open the demo / Ouvrir la démonstration](https://patlittle.github.io/demo-docs/)

A Jekyll website for teammates to maintain how-to content in GitHub without installing development tools. It uses the GC Design System basic page structure, expanded into four layouts: **basic page**, **section landing page**, **documentation with side navigation**, and **event**. This is an independent demonstration, not an official Registry service.

## For content editors / Pour les rédacteurs

- [English editing guide](content/en/editing.md)
- [Guide de rédaction français](content/fr/editing.md)
- [Copyable English starter files](templates/en/)
- [Modèles français à copier](templates/fr/)

Edit ordinary Markdown in `content/en/` and `content/fr/`. A shared `translation_key` pairs the two versions and generates the page language switch and `hreflang` metadata. Cards and guide chapter order are generated from front matter. The nested sidebar reads the existing “On this page” and “In this section” TOCs (and their French equivalents) from each chapter automatically. The current chapter opens by default. On wide screens the sidebar stays in view and scrolls independently when necessary. Each page provides a GitHub edit link. Submit both languages in the same pull request; builds validate the content before publication.

Les pages sont des fichiers Markdown dans `content/en/` et `content/fr/`. Un `translation_key` commun relie les versions. Les cartes et les menus sont générés à partir de l’en-tête YAML. Chaque page comprend un lien de modification dans GitHub. Proposez les deux langues dans la même demande de tirage.

## Initial content

The three Registry operations guide chapters are imported in full from the English pages requested and their official French counterparts, including 77 locally saved screenshots, source links, attribution and section anchors. See `source-manifest.json` for exact source URLs. Imported pages are editable snapshots, not live synchronizations. One missing anchor in the French upload guide has been repaired.

The event is explicitly fictional. Replace it with a real activity when ready.

## Local development

Requirements: Ruby 3.3, Bundler, Node.js 22 and Python 3.12 (validation only).

```sh
npm ci
npm run assets
bundle install
bundle exec ruby scripts/validate-content.rb
bundle exec ruby scripts/test-guide-toc.rb
bundle exec jekyll build
python scripts/validate-site.py
bundle exec jekyll serve
```

Open <http://localhost:4000/demo-docs/>. GitHub Markdown Preview does not render the full Jekyll layout. Pull requests run validation but do not deploy public previews.

`npm run assets` copies the **whole** `@gcds-core/components/dist/gcds` directory and the CSS Shortcuts distribution to `assets/vendor/`. Layouts reference those files with `relative_url`; lazy-loaded JavaScript chunks remain alongside the entry file. This avoids deploying `node_modules` and works beneath GitHub Pages' `/demo-docs/` project path. Dependencies and lockfiles are committed; generated assets and `_site` are not.

The custom layouts extend the [GC Design System basic page template](https://design-system.canada.ca/en/page-templates/basic/). They use installed npm components for the header, footer, headings, cards, side navigation and date modified. The official npm package supplies components; the repository supplies the Jekyll layouts.

## Deployment

GitHub Pages uses **GitHub Actions** as its publishing source (Settings → Pages → Build and deployment). The included workflow installs npm and Ruby dependencies, builds and validates the site, then deploys pushes to `main`. Pull requests build and validate only. No deployment secrets are needed. A new copy of this repository must also select GitHub Actions as its Pages source.

The canonical URL and project prefix are set in `_config.yml`. If moving the site, update `url` and `baseurl`, and pass the new prefix to `scripts/validate-site.py --baseurl /new-prefix` in CI. For a domain-root site, use `baseurl: ""` and `--baseurl ''`.

## Optional source re-import

Do not re-import to make routine editorial changes. The optional Python script is for maintainers and overwrites imported guide chapters when explicitly requested:

```sh
python -m pip install -r requirements-import.txt
python scripts/import-guides.py --overwrite
```

Review the diff and both languages before committing. Source content attribution is documented in [LICENSE-CONTENT.md](LICENSE-CONTENT.md).


## Decap CMS and Netlify

Open `/admin/` on either host to use Decap CMS 3.18.0. Four collections cover basic pages, documentation, landing pages and events. EN and FR appear side by side and save together. The save hook enforces language IDs and the shared translation key, updates modification dates and rejects incomplete bilingual pages. The editorial workflow stores drafts in GitHub branches/pull requests before publishing to `main`.

Editable pages are now in `content/en/` and `content/fr/`, the common parent required by Decap’s multiple-folder i18n support. `_plugins/content_urls.rb` preserves the original `/en/…` and `/fr/…` URLs. The Markdown remains usable in GitHub. The CMS loads a pinned npm distribution from the site, with its lazy-loaded chunks. Guide chapters use Markdown mode to preserve HTML anchors. Other page types offer rich text and Markdown.

`netlify.toml` provides a build for Netlify at a domain root, with preview-specific canonical URLs. GitHub Pages continues to use `/demo-docs/`. Image links created by the media widget are adjusted during rendering so both hosting paths work.

### One-time sign-in setup

The GitHub backend uses Netlify’s OAuth authentication service. Editors need GitHub push access to `PatLittle/demo-docs`. No client secret belongs in this repository.

1. Import this repository into Netlify as `patlittle-demo-docs` (or update `site_domain` in `admin/config.yml` if choosing another name).
2. Create a GitHub OAuth application with callback `https://api.netlify.com/auth/done`.
3. In that Netlify project, open **Project configuration → Security → OAuth → Install provider**. Choose GitHub and store the application's client ID and client secret there.
4. Open `/admin/` and sign in with GitHub. The CMS requests `public_repo` access because this is a public repository.

Until step 3 is complete, the editor login screen can load, but GitHub authentication and saving are not activated. Git Gateway is not used.

Sources: [Decap GitHub backend](https://decapcms.org/docs/github-backend/), [Decap i18n](https://decapcms.org/docs/i18n/), [Netlify OAuth provider setup](https://docs.netlify.com/manage/security/secure-access-to-sites/oauth-provider-tokens/).

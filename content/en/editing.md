---
layout: basic
lang: en
translation_key: editing
title: Editing this site
description: A guide for teammates who write and review content.
section: home
nav_order: 2
top_nav: true
---

## Use the content editor

[Open Decap CMS]({{ '/admin/' | relative_url }}). Sign in with GitHub after the Netlify authentication provider has been connected. Select a page type, open a page and edit EN and FR side by side. Complete both versions before saving. Save a draft, request review and publish after the build checks pass. Publishing merges the content into `main`.

The editor keeps language IDs and translation links aligned and updates the modification date. Guide chapters use Markdown mode to preserve their section anchors; other page types offer rich text and Markdown. Use **Site image / Image du site** to insert portable images. GitHub editing remains available below.

## Edit a page in your browser

1. Open the page you want to change and select **Edit this page on GitHub** near the bottom.
2. Sign in to GitHub. Select the pencil if the editor has not opened.
3. Change the text below the second `---` line. Use **Preview** to check your Markdown formatting. GitHub Preview shows the text, not the complete website layout.
4. Update `updated` at the top using `YYYY-MM-DD`.
5. Open the matching French file and make the corresponding change. The matching page has the same `translation_key`.
6. Select **Commit changes**, choose **Create a new branch for this commit and start a pull request**, and describe what changed. Add the French edit to the same branch.
7. Ask a teammate to review both languages. Check the successful **Build and deploy** result before merging. Changes merged to `main` publish automatically once GitHub Pages is configured.

A pull request is a proposed change. It lets your teammates review the content before it becomes public. You do not need to install software to follow these steps.

## Find the right file

| Content | English | French |
| --- | --- | --- |
| Account guide | `content/en/guide/your-account.md` | `content/fr/guide/your-account.md` |
| Proactive publication | `content/en/guide/proactive-publication.md` | `content/fr/guide/proactive-publication.md` |
| Uploading data | `content/en/guide/upload-data.md` | `content/fr/guide/upload-data.md` |
| Event example | `content/en/events/authoring-workshop.md` | `content/fr/events/authoring-workshop.md` |

The **Français / English** toggle links to the matching page, rather than the home page.

## Add a page

1. In the repository, open `templates/en/` and choose `basic.md`, `section.md`, `documentation.md` or `event.md`. Copy its contents.
2. In `content/en/`, use **Add file → Create new file**, choose a short filename such as `contact.md`, and paste the template.
3. Replace the example title, description and text. Give the page a unique `translation_key`, such as `contact`.
4. Create the matching file in `content/fr/` using the French template. Keep the same `translation_key`; use `lang: fr` and French content.
5. Propose both files in one pull request. Every published page must have an English and French version.

### Choose a layout

| Layout | Use it for | Special fields |
| --- | --- | --- |
| `basic` | A simple information page | None |
| `section` | A landing page with topic cards | `child_section` |
| `documentation` | A guide chapter with a side menu | `section`, `nav_order` |
| `event` | An activity with date, location and agenda | `starts_at`, `ends_at`, `timezone`, `location` |

Set `section` to the landing page's `child_section` value to add a card there automatically. Pages with the same `section` share a documentation menu; `nav_order` sets their order. Each language uses the same section names. To add a link to the top navigation, set `top_nav: true` and a `nav_order` number. Templates are excluded from publication.

## The information at the top

The block between the `---` lines is called front matter. Keep the field names in English in both languages.

```yaml
---
layout: basic
lang: en
translation_key: contact
title: "Contact us"
description: "How to reach the team."
updated: "2026-12-02"
section: home
nav_order: 5
---
```

Use quotation marks around titles or descriptions that contain a colon. Keep `lang` as `en` or `fr`. Do not translate `translation_key` or `section`. Use ISO dates (`YYYY-MM-DD`); event times also include an offset, such as `2027-01-20T13:00:00-05:00`. Use an IANA time zone such as `America/Toronto`.

The guide sidebar automatically reuses the **On this page** and **In this section** lists in your Markdown, including nested lists. Update those lists when adding or renaming sections; their links must point to the matching section anchors. There is no separate sidebar menu to edit.

## Markdown essentials

```markdown
## Section heading

A paragraph with **bold words** and *emphasis*.

- A list item
- Another item

[Link text](https://example.com)
```

Use `##` for sections: the layout already provides the page title. Keep headings descriptive. Add meaningful alternative text for images. The imported guides include HTML anchors such as `<a id="registry-account"></a>`; keep them so existing section links continue to work.

For a link inside this website, include the project path automatically with Liquid:

{% raw %}
```liquid
[Your account]({{ '/en/guide/your-account/' | relative_url }})
![Describe the image]({{ '/assets/images/example.png' | relative_url }})
```
{% endraw %}

Upload images under `assets/images/` using **Add file → Upload files**. Use filenames without spaces. Replace the example image path above with an image you uploaded.

## Review before publishing

- Read both language versions and test their language switch.
- Check links, headings, image descriptions and dates.
- Confirm that the pull request's build check passed. That check builds the site and checks internal links, images, section anchors and language pairs.
- GitHub's Markdown preview is not a full site preview. For a rendered preview, ask a maintainer to use the local setup in the README. Pull requests validate the site but do not publish a public preview.

## Imported source content

The three guide chapters were imported on December 2, 2026 from their official English and French sources. Their screenshots are saved in this repository. Each chapter links back to its original page. Imported content is a snapshot; updating this site does not change open.canada.ca. Maintain the pages here as normal Markdown. The optional import script requires an explicit overwrite flag to protect editorial changes.

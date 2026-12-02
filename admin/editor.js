/* global CMS */
(function () {
  function prepareBilingualEntry(entry) {
    const english = entry.get('data');
    const french = entry.getIn(['i18n', 'fr', 'data']);
    if (!english || !french || !english.get('title') || !french.get('title') || !english.get('body') || !french.get('body')) {
      throw new Error('Complete both EN and FR titles and content before saving. / Complétez les titres et le contenu EN et FR avant d’enregistrer.');
    }
    const today = new Date().toISOString().slice(0, 10);
    const key = english.get('translation_key');
    return entry
      .setIn(['data', 'lang'], 'en')
      .setIn(['data', 'updated'], today)
      .setIn(['i18n', 'fr', 'data', 'lang'], 'fr')
      .setIn(['i18n', 'fr', 'data', 'translation_key'], key)
      .setIn(['i18n', 'fr', 'data', 'updated'], today);
  }
  CMS.registerEventListener({ name: 'preSave', handler: ({ entry }) => prepareBilingualEntry(entry) });
  CMS.registerEditorComponent({
    id: 'jekyll-image',
    label: 'Site image / Image du site',
    fields: [
      { name: 'image', label: 'Image', widget: 'image' },
      { name: 'alt', label: 'Alternative text / Texte de remplacement', widget: 'string' }
    ],
    pattern: /^!\[(.*?)\]\(\{\{\s*['"](.+?)['"]\s*\|\s*relative_url\s*\}\}\)$/,
    fromBlock: match => ({ alt: match[1], image: match[2] }),
    toBlock: data => `![${data.alt}]({{ '${data.image}' | relative_url }})`,
    toPreview: data => {
      const img = document.createElement('img');
      img.src = window.DEMO_DOCS_BASEURL + data.image;
      img.alt = data.alt;
      img.style.maxWidth = '100%';
      return img.outerHTML;
    }
  });
  CMS.init();
}());

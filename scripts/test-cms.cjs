const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const { fromJS } = require('immutable');
const yaml = require('js-yaml');
let preSave;
const CMS = {
  registerEventListener: ({ name, handler }) => { if (name === 'preSave') preSave = handler; },
  registerEditorComponent: () => {},
  init: () => {}
};
vm.runInNewContext(fs.readFileSync('admin/editor.js', 'utf8'), { CMS, Date });
const source = fromJS({ data: { title: 'Guide', body: '<a id="keep"></a>\n\n## Heading', lang: 'en', translation_key: 'guide' }, i18n: { fr: { data: { title: 'Guide FR', body: 'Texte français', lang: 'en', translation_key: 'wrong' } } } });
const saved = preSave({ entry: source });
assert.equal(saved.getIn(['data', 'lang']), 'en');
assert.equal(saved.getIn(['i18n', 'fr', 'data', 'lang']), 'fr');
assert.equal(saved.getIn(['i18n', 'fr', 'data', 'translation_key']), 'guide');
assert.equal(saved.getIn(['data', 'body']), source.getIn(['data', 'body']));
assert.equal(saved.getIn(['data', 'updated']), saved.getIn(['i18n', 'fr', 'data', 'updated']));
assert.throws(() => preSave({ entry: source.delete('i18n') }), /Complete both EN and FR/);
const config = yaml.load(fs.readFileSync('admin/config.yml', 'utf8'));
assert.equal(config.backend.repo, 'PatLittle/demo-docs');
assert.equal(config.backend.branch, 'main');
assert.equal(config.publish_mode, 'editorial_workflow');
assert.deepEqual(config.i18n.locales, ['en', 'fr']);
assert.equal(config.i18n.structure, 'multiple_folders');
const layouts = new Set(config.collections.map(c => c.filter.value));
assert.deepEqual([...layouts].sort(), ['basic', 'documentation', 'event', 'section']);
// Every current page must have exactly one editing collection, with known fields.
for (const locale of ['en', 'fr']) {
  for (const path of fs.readdirSync(`content/${locale}`, { recursive: true }).filter(p => p.endsWith('.md'))) {
    const content = fs.readFileSync(`content/${locale}/${path}`, 'utf8');
    const data = yaml.load(content.split(/^---\s*$/m)[1]);
    const matches = config.collections.filter(c => c.filter.value === data.layout);
    assert.equal(matches.length, 1, `${locale}/${path}: no unique editing collection`);
    const names = new Set(matches[0].fields.map(f => f.name));
    for (const key of Object.keys(data)) assert(names.has(key), `${locale}/${path}: unmapped field ${key}`);
  }
}
console.log('CMS checks passed: paired saves, language IDs, dates, anchors, collections and all existing fields.');

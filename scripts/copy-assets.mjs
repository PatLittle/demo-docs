import { cpSync, mkdirSync } from 'node:fs';
mkdirSync('assets/vendor', { recursive: true });
cpSync('node_modules/@gcds-core/components/dist/gcds', 'assets/vendor/gcds', { recursive: true });
cpSync('node_modules/@gcds-core/css-shortcuts/dist', 'assets/vendor/css-shortcuts', { recursive: true });
console.log('Copied npm GC Design System assets, including lazy-loaded chunks.');

cpSync('node_modules/decap-cms/dist', 'assets/vendor/decap', { recursive: true, filter: source => !source.endsWith('.map') });

import js from '@eslint/js';
import globals from 'globals';

export default [
  // the 3D bundle and sw.js are written by a build; the template of sw.js holds two placeholders
  { ignores: ['static/hive/', 'static/sw.js', 'page/', '**/work/', '**/node_modules/'] },
  js.configs.recommended,
  {
    languageOptions: { globals: { ...globals.browser, ...globals.worker } },
    rules: {
      eqeqeq: ['error', 'always', { null: 'ignore' }],
      'no-empty': ['error', { allowEmptyCatch: true }],
      'no-var': 'error',
      'prefer-const': 'error',
    },
  },
];

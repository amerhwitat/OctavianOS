import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const js = readFileSync('desktop/aurora-shell/assets/shell.js', 'utf8');
const css = readFileSync('desktop/aurora-shell/assets/shell.css', 'utf8');
const session = readFileSync('userspace/bin/aurora-session', 'utf8');
const makefile = readFileSync('userspace/Makefile', 'utf8');

test('all boot-selectable desktop profiles exist in the browser shell', () => {
  for (const id of ['aurora', 'marine', 'freexp', 'freewin11']) {
    assert.match(js, new RegExp('^\\s*' + id + ':', 'm'));
    assert.ok(css.includes('html[data-profile="' + id + '"]'));
  }
});

test('profile is passed to the shell and resolver is installed in the image', () => {
  assert.match(session, /profile=\$\{profile\}/);
  assert.ok(makefile.includes('bin/aurora-profile-resolve'));
  assert.match(session, /SESSION_CONF=/);
});

import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { resolveExportDir, exportFileName, copyExport } from '../lib/export.js';

test('文件名：日期_播客_标题.md', () => {
  const name = exportFileName('万物生长FM', { pubDate: new Date(2026, 11, 8).getTime(), title: '控糖的真相' });
  assert.equal(name, '2026-12-08_万物生长FM_控糖的真相.md');
});

test('同时导出两种内容时加后缀区分', () => {
  const episode = { pubDate: new Date(2026, 0, 2).getTime(), title: '面基' };
  const notes = exportFileName('播客', episode, 'notes', true);
  const transcript = exportFileName('播客', episode, 'transcript', true);
  assert.equal(notes, '2026-01-02_播客_面基_专家访谈稿.md');
  assert.equal(transcript, '2026-01-02_播客_面基_逐字稿.md');
  assert.notEqual(notes, transcript);
});

test('文件名里的非法字符会被替换', () => {
  const name = exportFileName('a/b:c', { pubDate: Date.now(), title: 'x*y?z' });
  assert.ok(!/[\\/:*?"<>|]/.test(name.replace(/\.md$/, '')));
});

test('导出目录：留空落到 ~/Downloads/播客笔记，绝对路径原样用，相对路径报错', () => {
  assert.equal(resolveExportDir(''), path.join(os.homedir(), 'Downloads', '播客笔记'));
  assert.equal(resolveExportDir('/tmp/out'), '/tmp/out');
  assert.throws(() => resolveExportDir('relative/dir'), /绝对路径/);
});

test('复制导出：首次写入，第二次判为同名冲突', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'dpn-export-'));
  const source = path.join(dir, 'source.md');
  fs.writeFileSync(source, '# hello', 'utf8');
  const targetDir = path.join(dir, 'out');
  const first = copyExport({ sourcePath: source, dir: targetDir, fileName: 'a.md' });
  assert.equal(first.written, true);
  assert.equal(first.conflict, false);
  assert.equal(fs.readFileSync(first.path, 'utf8'), '# hello');
  const second = copyExport({ sourcePath: source, dir: targetDir, fileName: 'a.md' });
  assert.equal(second.written, false);
  assert.equal(second.conflict, true);
  const forced = copyExport({ sourcePath: source, dir: targetDir, fileName: 'a.md', overwrite: true });
  assert.equal(forced.written, true);
});

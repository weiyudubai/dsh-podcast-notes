import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { safeName, dateStamp } from './store.js';

export const EXPORT_KINDS = ['notes', 'transcript'];

const KIND_LABELS = {
  notes: '专家访谈稿',
  transcript: '逐字稿',
};

/**
 * 导出目录：显式给就用给的，否则落到 ~/Downloads/播客笔记。
 * 只收绝对路径，避免相对路径在不同 cwd 下落错地方。
 */
export function resolveExportDir(dir) {
  const value = String(dir ?? '').trim();
  if (!value) return path.join(os.homedir(), 'Downloads', '播客笔记');
  if (!path.isAbsolute(value)) throw new Error('导出目录必须是绝对路径');
  return path.resolve(value);
}

/**
 * 文件名统一为「日期_播客_标题[_内容类型].md」。
 * 同时导出逐字稿和专家访谈稿时，用后缀区分，避免互相覆盖。
 */
export function exportFileName(feedTitle, episode, kind = 'notes', withKindSuffix = false) {
  const stamp = dateStamp(episode?.pubDate || Date.now());
  const feedPart = safeName(feedTitle || '播客', 40);
  const titlePart = safeName(episode?.title || '未命名', 60);
  const suffix = withKindSuffix ? `_${KIND_LABELS[kind] || kind}` : '';
  return `${stamp}_${feedPart}_${titlePart}${suffix}.md`;
}

/**
 * 把一集的逐字稿/笔记复制到导出目录。
 * 不移动原文件：podcast-data 里的归档始终是源。
 */
export function copyExport({ sourcePath, dir, fileName, overwrite = false }) {
  const target = path.join(dir, fileName);
  if (fs.existsSync(target) && !overwrite) {
    return { path: target, written: false, conflict: true };
  }
  fs.mkdirSync(dir, { recursive: true });
  fs.copyFileSync(sourcePath, target);
  return { path: target, written: true, conflict: false };
}

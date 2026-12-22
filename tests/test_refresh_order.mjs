import test from 'node:test';
import assert from 'node:assert/strict';
import { orderFeedsForRefresh } from '../lib/refresh-order.js';

test('刷新顺序：喜马拉雅在前，其他直连其次，RSSHub 最后，同组保持原顺序', () => {
  const feeds = [
    { id: 'rsshub-host', url: 'https://rsshub.example/other/1' },
    { id: 'other-1', url: 'https://feeds.transistor.fm/show' },
    { id: 'ximalaya-www', url: 'https://www.ximalaya.com/album/1.xml' },
    { id: 'xiaoyuzhou-path', url: 'https://mirror.example/xiaoyuzhou/podcast/abc' },
    { id: 'ximalaya-apex', url: 'https://ximalaya.com/album/2.xml' },
    { id: 'other-2', url: 'https://feed.xyzfm.space/abc' },
  ];
  const original = feeds.map((feed) => feed.id);
  const ordered = orderFeedsForRefresh(feeds);

  assert.deepEqual(ordered.map((feed) => feed.id), [
    'ximalaya-www',
    'ximalaya-apex',
    'other-1',
    'other-2',
    'rsshub-host',
    'xiaoyuzhou-path',
  ]);
  assert.deepEqual(feeds.map((feed) => feed.id), original, '不能改调用方传入的数组');
});

test('喜马拉雅域名匹配不能把名字里带 ximalaya 的无关域名算进去', () => {
  const feeds = [
    { id: 'lookalike', url: 'https://notximalaya.example/feed.xml' },
    { id: 'real', url: 'https://www.ximalaya.com/album/1.xml' },
  ];
  assert.deepEqual(orderFeedsForRefresh(feeds).map((feed) => feed.id), ['real', 'lookalike']);
});

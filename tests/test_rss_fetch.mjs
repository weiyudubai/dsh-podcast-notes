import test from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';
import { fetchFeed } from '../lib/rss.js';

const RSS = [
  '<?xml version="1.0" encoding="UTF-8"?>',
  '<rss version="2.0"><channel>',
  '<title>测试播客</title><link>https://example.com/show</link>',
  '<item><title>测试单集</title><guid>ep-1</guid>',
  '<pubDate>Fri, 18 Dec 2026 08:00:00 GMT</pubDate>',
  '<enclosure url="https://example.com/audio/1.mp3" type="audio/mpeg"/></item>',
  '</channel></rss>',
].join('');

function listen(server) {
  return new Promise((resolve, reject) => {
    server.once('error', reject);
    server.listen(0, '127.0.0.1', () => resolve(server.address().port));
  });
}

function close(server) {
  return new Promise((resolve) => server.close(resolve));
}

test('走代理连接失败时，自动直连并拿到 RSS', async (t) => {
  let feedHits = 0;
  let proxyHits = 0;
  const feedServer = http.createServer((req, res) => {
    feedHits += 1;
    res.writeHead(200, { 'content-type': 'application/rss+xml; charset=utf-8' });
    res.end(RSS);
  });
  const proxy = http.createServer((req) => {
    proxyHits += 1;
    req.socket.destroy();
  });
  const feedPort = await listen(feedServer);
  const proxyPort = await listen(proxy);
  t.after(async () => {
    await close(feedServer);
    await close(proxy);
  });

  const parsed = await fetchFeed(`http://127.0.0.1:${feedPort}/feed.xml`, {
    timeoutMs: 5000,
    proxy: `http://127.0.0.1:${proxyPort}`,
  });

  assert.equal(parsed.title, '测试播客');
  assert.equal(parsed.episodes.length, 1);
  assert.equal(feedHits, 1);
  assert.equal(proxyHits, 1, '代理失败后只尝试一次，不自动重试');
});

test('代理收到了正常回应但内容不是 RSS，不误判为代理故障', async (t) => {
  let feedHits = 0;
  const feedServer = http.createServer((req, res) => {
    feedHits += 1;
    res.writeHead(200, { 'content-type': 'application/rss+xml' });
    res.end(RSS);
  });
  const proxy = http.createServer((req, res) => {
    res.writeHead(200, { 'content-type': 'text/html' });
    res.end('<html><body>限流提示页</body></html>');
  });
  const feedPort = await listen(feedServer);
  const proxyPort = await listen(proxy);
  t.after(async () => {
    await close(feedServer);
    await close(proxy);
  });

  await assert.rejects(
    fetchFeed(`http://127.0.0.1:${feedPort}/feed.xml`, {
      timeoutMs: 5000,
      proxy: `http://127.0.0.1:${proxyPort}`,
    }),
    /RSS 里没有解析到单集/,
  );
  assert.equal(feedHits, 0, '服务器已回应错误内容时，不再换直连重试');
});

test('429 带 Retry-After：给出等待时间，不当成解析失败', async (t) => {
  const server = http.createServer((req, res) => {
    res.writeHead(429, { 'retry-after': '120' });
    res.end();
  });
  const port = await listen(server);
  t.after(() => close(server));

  await assert.rejects(
    fetchFeed(`http://127.0.0.1:${port}/feed.xml`, { timeoutMs: 5000, proxy: '' }),
    (error) => {
      assert.equal(error.httpStatus, 429);
      assert.equal(error.retryAfterSeconds, 120);
      assert.match(error.message, /暂时限流.*2 分钟后再试/);
      return true;
    },
  );
});

test('代理收到 429 时直接报限流，不再换直连重复请求', async (t) => {
  let feedHits = 0;
  const feedServer = http.createServer((req, res) => {
    feedHits += 1;
    res.writeHead(200, { 'content-type': 'application/rss+xml' });
    res.end(RSS);
  });
  const proxy = http.createServer((req, res) => {
    res.writeHead(429, { 'retry-after': '120' });
    res.end();
  });
  const feedPort = await listen(feedServer);
  const proxyPort = await listen(proxy);
  t.after(async () => {
    await close(feedServer);
    await close(proxy);
  });

  await assert.rejects(
    fetchFeed(`http://127.0.0.1:${feedPort}/feed.xml`, {
      timeoutMs: 5000,
      proxy: `http://127.0.0.1:${proxyPort}`,
    }),
    (error) => {
      assert.equal(error.httpStatus, 429);
      assert.equal(error.retryAfterSeconds, 120);
      return true;
    },
  );
  assert.equal(feedHits, 0, '限流不是代理故障，不能换直连再消耗一次额度');
});

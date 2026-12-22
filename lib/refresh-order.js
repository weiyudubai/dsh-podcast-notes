/**
 * 批量刷新时的排队顺序：喜马拉雅最先，其他直连源其次，RSSHub 最后。
 * 这里只调整请求先后，不改变并发数，也不改变限流按域名冷却的规则。
 */
function refreshPriority(feed) {
  let url;
  try {
    url = new URL(feed.url);
  } catch {
    return 1;
  }
  const host = url.hostname.toLowerCase();
  if (host === 'ximalaya.com' || host.endsWith('.ximalaya.com')) return 0;
  if (/rsshub/i.test(host) || /(?:^|\/)xiaoyuzhou\/podcast\//i.test(url.pathname)) return 2;
  return 1;
}

export function orderFeedsForRefresh(feeds) {
  return feeds
    .map((feed, index) => ({ feed, index, priority: refreshPriority(feed) }))
    .sort((a, b) => a.priority - b.priority || a.index - b.index)
    .map((entry) => entry.feed);
}

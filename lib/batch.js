/**
 * 以最多 limit 个并发跑完 items，结果顺序与输入一致。
 * worker 自己负责把错误转成结果（刷新时的单个播客失败不能拖垮整批）。
 */
export async function runWithConcurrency(items, limit, worker) {
  const list = [...items];
  if (!list.length) return [];
  const concurrency = Math.max(1, Math.min(Math.trunc(Number(limit)) || 1, list.length));
  const results = new Array(list.length);
  let next = 0;
  const loop = async () => {
    while (next < list.length) {
      const index = next;
      next += 1;
      results[index] = await worker(list[index], index);
    }
  };
  await Promise.all(Array.from({ length: concurrency }, loop));
  return results;
}

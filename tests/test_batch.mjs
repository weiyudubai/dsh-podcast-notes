import test from 'node:test';
import assert from 'node:assert/strict';
import { runWithConcurrency } from '../lib/batch.js';

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

test('并发池最多同时跑 limit 个，结果顺序不变', async () => {
  let active = 0;
  let peak = 0;
  const results = await runWithConcurrency([1, 2, 3, 4, 5], 2, async (value, index) => {
    active += 1;
    peak = Math.max(peak, active);
    await sleep(value === 1 ? 30 : 5);
    active -= 1;
    return value * 10 + index;
  });
  assert.equal(peak, 2);
  assert.deepEqual(results, [10, 21, 32, 43, 54]);
});

test('空列表直接返回，0 个名额按 1 个处理', async () => {
  assert.deepEqual(await runWithConcurrency([], 3, async () => 1), []);
  let active = 0;
  let peak = 0;
  await runWithConcurrency([1, 2, 3], 0, async () => {
    active += 1;
    peak = Math.max(peak, active);
    await sleep(5);
    active -= 1;
  });
  assert.equal(peak, 1);
});

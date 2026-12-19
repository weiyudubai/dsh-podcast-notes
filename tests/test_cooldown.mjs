import test from 'node:test';
import assert from 'node:assert/strict';
import { HostCooldown, waitLabel } from '../lib/cooldown.js';

test('限流冷却按主机计算，期间跳过，到期自动恢复', () => {
  const cooldown = new HostCooldown();
  cooldown.block('rsshub.example', 120, 1000);
  assert.equal(cooldown.remaining('rsshub.example', 1000), 120000);
  assert.equal(cooldown.remaining('rsshub.example', 2000), 119000);
  assert.equal(cooldown.remaining('other.example', 2000), 0);
  assert.equal(cooldown.remaining('rsshub.example', 121000), 0);
});

test('重复限流只延长，不缩短，等待文案按秒或分钟显示', () => {
  const cooldown = new HostCooldown();
  cooldown.block('rsshub.example', 120, 1000);
  cooldown.block('rsshub.example', 30, 1000);
  assert.equal(cooldown.remaining('rsshub.example', 1000), 120000);
  cooldown.block('rsshub.example', 300, 1000);
  assert.equal(cooldown.remaining('rsshub.example', 1000), 300000);
  assert.equal(waitLabel(45_000), '45 秒');
  assert.equal(waitLabel(300_400), '6 分钟');
});

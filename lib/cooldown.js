/**
 * 记住某个 RSS 主机被限流到什么时候。只放在运行期内存里：
 * 刷新/自动刷新在这段时间内直接跳过该主机，不再发请求。
 */
export class HostCooldown {
  constructor() {
    this.until = new Map();
  }

  remaining(host, now = Date.now()) {
    const until = this.until.get(host) || 0;
    if (until <= now) {
      if (this.until.has(host)) this.until.delete(host);
      return 0;
    }
    return until - now;
  }

  block(host, seconds, now = Date.now()) {
    if (!host || !Number.isFinite(seconds) || seconds <= 0) return;
    const until = now + seconds * 1000;
    if (until > (this.until.get(host) || 0)) this.until.set(host, until);
  }
}

export function waitLabel(ms) {
  const seconds = Math.max(1, Math.ceil(ms / 1000));
  if (seconds >= 60) return `${Math.ceil(seconds / 60)} 分钟`;
  return `${seconds} 秒`;
}

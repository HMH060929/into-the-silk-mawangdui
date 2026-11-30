'use strict';

// Starts the installed VS Code Live Server from the sole project root.
// The detached child stays alive when the launcher or Codex task exits.
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const http = require('node:http');
const { spawn } = require('node:child_process');

const root = path.resolve(__dirname, '../..');
const address = 'http://127.0.0.1:8766/';

function liveServerPath() {
  const extensions = path.join(os.homedir(), '.vscode', 'extensions');
  const candidates = fs.readdirSync(extensions)
    .filter(name => name.startsWith('ritwickdey.liveserver-'))
    .sort((a, b) => b.localeCompare(a, undefined, { numeric: true }));
  for (const name of candidates) {
    const modulePath = path.join(extensions, name, 'node_modules', 'live-server');
    if (fs.existsSync(path.join(modulePath, 'package.json'))) return modulePath;
  }
  throw new Error('未找到已安装的 VS Code Live Server 扩展。');
}

function probe() {
  return new Promise((resolve, reject) => {
    const request = http.get(address + 'index.html', response => {
      const chunks = [];
      response.on('data', chunk => chunks.push(chunk));
      response.on('error', reject);
      response.on('end', () => {
        const served = Buffer.concat(chunks).toString('utf8').replace(
          /<!-- Code injected by live-server -->\r?\n<script>[\s\S]*?<\/script>\r?\n/,
          ''
        );
        const expected = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
        if (response.statusCode !== 200 || served !== expected) {
          reject(new Error('8766 端口正在提供其他内容，未启动重复服务。请检查该端口的运行项目。'));
        } else resolve(true);
      });
    });
    request.setTimeout(2000, () => request.destroy(new Error('本地服务响应超时。')));
    request.on('error', error => error.code === 'ECONNREFUSED' ? resolve(false) : reject(error));
  });
}

async function main() {
  if (!fs.existsSync(path.join(root, 'index.html'))) {
    throw new Error('根目录缺少 index.html，请保持启动文件与项目目录结构完整。');
  }

  if (process.argv.includes('--serve')) {
    process.chdir(root);
    require(liveServerPath()).start({
      root,
      host: '127.0.0.1',
      port: 8766,
      open: false,
      watch: ['index.html', 'css', 'html', 'assets', 'fonts'],
      logLevel: 1
    });
    return;
  }

  if (!await probe()) {
    // Check dependencies before detaching, so any error remains visible.
    liveServerPath();
    const output = fs.openSync(path.join(__dirname, 'server.log'), 'a');
    let child;
    try {
      child = spawn(process.execPath, [__filename, '--serve'], {
        cwd: root,
        detached: true,
        windowsHide: true,
        stdio: ['ignore', output, output]
      });
    } finally {
      fs.closeSync(output);
    }
    await new Promise((resolve, reject) => {
      child.once('spawn', resolve);
      child.once('error', reject);
    });
    child.unref();
    let ready = false;
    for (let attempt = 0; attempt < 24; attempt++) {
      await new Promise(resolve => setTimeout(resolve, 250));
      if (await probe()) { ready = true; break; }
    }
    if (!ready) throw new Error('Live Server 未能启动，请查看 docs/local-preview/server.log。');
  }

  console.log('一帛入梦已就绪：' + address);
  if (process.argv.includes('--open')) {
    const open = require(path.join(path.dirname(liveServerPath()), 'opn'));
    await open(address, { wait: false });
  }
}

main().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});

const { URL } = require('node:url');

const deploymentUrl = new URL(process.env.YORI_APP_URL || 'about:blank');
const allowHttp = process.env.ALLOW_HTTP_APP_URL === '1';
const validProtocol = deploymentUrl.protocol === 'https:' || (allowHttp && deploymentUrl.protocol === 'http:');
if (!validProtocol || deploymentUrl.username || deploymentUrl.password) {
  throw new Error('Set YORI_APP_URL to the internal HTTPS site URL (or set ALLOW_HTTP_APP_URL=1 for HTTP test builds) before building.');
}

module.exports = {
  appId: 'com.yagent.desktop',
  productName: 'Y-Agent',
  files: ['main.cjs', 'preload.cjs', 'windows-update.cjs', 'package.json'],
  extraMetadata: { deploymentUrl: deploymentUrl.href },
  publish: { provider: 'generic', url: new URL('/desktop-updates/', deploymentUrl).href },
  win: { target: 'nsis' },
};

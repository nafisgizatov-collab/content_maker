const fs = require('node:fs');
const http = require('node:http');
const path = require('node:path');
const file = process.argv[2];
if (!file || !/\.mp4$/i.test(file) || !fs.statSync(file).isFile()) {
  throw Error('Укажите путь к MP4');
}
const size = fs.statSync(file).size;
const html = fs.readFileSync(path.join(__dirname, 'review-player.html'));
const server = http.createServer((req, res) => {
  const fail = code => { res.writeHead(code); res.end(); };
  if (req.headers.host !== '127.0.0.1:' + server.address().port) return fail(403);
  if (!['GET', 'HEAD'].includes(req.method)) return fail(405);
  res.setHeader('Cache-Control', 'no-store');
  if (req.url === '/') {
    res.writeHead(200, {'Content-Type':'text/html;charset=UTF-8'});
    return res.end(html);
  }
  if (req.url !== '/episode') return fail(404);
  const range = req.headers.range;
  const match = range && /^bytes=(\d+)-(\d*)$/.exec(range);
  const start = match ? Number(match[1]) : 0;
  const end = match && match[2] ? Math.min(Number(match[2]),size-1) : size-1;
  if ((range && !match) || start > end) {
    res.setHeader('Content-Range','bytes */'+size);
    return fail(416);
  }
  if (range) res.setHeader('Content-Range','bytes '+start+'-'+end+'/'+size);
  res.writeHead(range ? 206 : 200, {
    'Content-Type':'video/mp4','Accept-Ranges':'bytes','Content-Length':end-start+1
  });
  if (req.method === 'HEAD') return res.end();
  const stream=fs.createReadStream(file,{start,end});
  stream.on('error',()=>res.destroy());
  res.on('close',()=>stream.destroy());
  stream.pipe(res);
});
server.listen(0,'127.0.0.1',()=>console.log('http://127.0.0.1:'+server.address().port+'/'));
setTimeout(()=>server.close(), 20*60*1000).unref();

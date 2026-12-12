// node docs/design-system/build.cjs [characters-local]
const fs=require('node:fs'),path=require('node:path');
const dir=path.resolve(process.argv[2]||path.join(__dirname,'../../characters-local'));
const t=require('./tokens.json');
const files={winter:'winter-ski-v1/zi-01-shot-01-v1.png',avatar:'avatar-aigul-ryzhik.png',sheet:'aygul-kamilla-cel-10-v1.png',cover:'da01-remotion/DA-01-cover.png',movie:'da01-remotion/DA-01-SilentBreath.mp4',room:'da01-remotion/public/fixed-attic.png',still:'da01-remotion/cover-ref.png'};
const html=fs.readFileSync(path.join(__dirname,'guide.html'),'utf8').replace('/*COVER*/',()=>fs.readFileSync(path.join(__dirname,'cover.js'),'utf8')).replaceAll('/*TOKENS*/null',JSON.stringify(t)).replace(/@asset:(\w+)/g,(_,key)=>{
 const file=files[key];
 return 'data:'+(file.endsWith('.mp4')?'video/mp4':'image/png')+';base64,'+fs.readFileSync(path.join(dir,file)).toString('base64');
});
if(t.safe.top+t.safe.bottom>=t.reel.height||t.pilot.cues.some(([f],i)=>f>=t.pilot.frames||i&&f<=t.pilot.cues[i-1][0]))throw Error('Проверьте поля и тайминг');
const out=path.join(dir,'ai.cherdak.html');
fs.writeFileSync(out,html);console.log(out,fs.statSync(out).size);

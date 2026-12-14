// node docs/design-system/build.cjs [characters-local]
const fs=require('node:fs'),path=require('node:path');
const dir=path.resolve(process.argv[2]||path.join(__dirname,'../../characters-local'));
const t=require('./tokens.json');
const files={winter:'winter-ski-v1/zi-01-shot-01-v1.png',avatar:'avatar-aigul-ryzhik.png',sheet:'aygul-kamilla-cel-10-v1.png',cover:'da01-remotion/DA-01-cover.png',movie:'da01-remotion/DA-01-SilentBreath.mp4',room:'da01-remotion/public/fixed-attic.png',still:'da01-remotion/cover-ref.png'};
const {execFileSync}=require('node:child_process');
const remotion=path.join(dir,'da01-remotion');
const bundled=path.join(remotion,'node_modules/@ffmpeg-installer/win32-x64/ffmpeg.exe');
const ffmpeg=process.env.FFMPEG_PATH || (fs.existsSync(bundled)?bundled:'ffmpeg');
const episodes=[
 ['DA-01-SilentBreath','Не моя рука'],['winter/ZI-01-tracks','Последний раз'],
 ['window/ZI-02-25s','Не стирай!'],['fir/ZI-03-v2','Ещё пять минуточек'],
 ['batch/MG-01-v5-glasses','Тихо, запись!'],['batch/EP06-release/EP06-v3','Секрет на последней'],
 ['batch/EP07-v4','Это моя?'],['batch/EP08-v6','Обмен без сдачи'],['batch/EP09-v17','Пять минут!'],
 ['batch/EP10-v7','Почти полная'],['batch/EP11-v2','Мы спим!'],['batch/EP12-v4','До весны!'],
 ['batch/EP13-v10','Одна такая'],['batch/EP14-v2','Пиковая дама'],['batch/EP15-v31','До дома'],
 ['batch/EP16-v6','До завтра'],['batch/EP17-v23','А можно я последняя?']
];
function portrait([ep,time,x,y,size,label]){
 const [file,title]=episodes[ep-1];
 const filter=`crop=iw*${size}/230:iw*${size}/230:iw*${x}/230:iw*${y}/230,scale=640:640:flags=lanczos,setsar=1`;
 const data=execFileSync(ffmpeg,['-loglevel','error','-ss',String(time),'-i',path.join(remotion,file+'.mp4'),
   '-frames:v','1','-vf',filter,'-q:v','2','-f','image2pipe','-c:v','mjpeg','pipe:1'],{windowsHide:true});
 if(!data.length)throw Error('Нет кадра '+file+' на '+time+' с');
 return {ep,title,time,label,src:'data:image/jpeg;base64,'+data.toString('base64')};
}
const cast=require('./cast.cjs').map(([name,role,story,look,motion,frames,sheet])=>{
 const card={name,role,story,look,motion,frames:frames.map(portrait)};
 if(sheet){
  card.id=sheet.id;
  card.sheet='data:image/png;base64,'+fs.readFileSync(path.join(dir,sheet.file)).toString('base64');
  card.frames.unshift(...sheet.labels.map((label,index)=>({label,view:['both','left','right'][index]})));
 }
 return card;
});
const html=fs.readFileSync(path.join(__dirname,'guide.html'),'utf8')
 .replace(/<script id="open-album">.*?<\/script>/,'')
 .replace('/*CAST*/[]',()=>JSON.stringify(cast))
 .replace('/*COVER*/',()=>fs.readFileSync(path.join(__dirname,'cover.js'),'utf8')).replaceAll('/*TOKENS*/null',JSON.stringify(t)).replace(/@asset:(\w+)/g,(_,key)=>{
 const file=files[key];
 return 'data:'+(file.endsWith('.mp4')?'video/mp4':'image/png')+';base64,'+fs.readFileSync(path.join(dir,file)).toString('base64');
});
if(t.safe.top+t.safe.bottom>=t.reel.height||t.pilot.cues.some(([f],i)=>f>=t.pilot.frames||i&&f<=t.pilot.cues[i-1][0]))throw Error('Проверьте поля и тайминг');
const out=path.join(dir,'ai.cherdak.html');
fs.writeFileSync(out,html);console.log(out,fs.statSync(out).size);

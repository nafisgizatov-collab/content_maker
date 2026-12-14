// Run from the local Remotion project. The sheets document coverage, not approval.
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process')
const local=require('node:module').createRequire(path.resolve('package.json'))
const {createCanvas,ImageData}=local('@napi-rs/canvas')
const ff=local.resolve('@ffmpeg-installer/win32-x64/ffmpeg.exe')
const [file,out,width='90']=process.argv.slice(2)
const w=Number(width), h=Math.round(w*16/9), cols=15, rows=10, cap=cols*rows
if(!file||!out||!Number.isInteger(w)||w<54||w>360)throw Error('node frames.cjs video.mp4 NEW_FOLDER [width]')
fs.mkdirSync(out)
const ffmpeg=cp.spawn(ff,['-loglevel','error','-xerror','-i',file,'-map','0:v:0','-an','-vsync','0','-vf','scale='+w+':'+h,'-f','rawvideo','-pix_fmt','rgba','-'],{stdio:['ignore','pipe','inherit']})
let n=0, buf=Buffer.alloc(0), sheet, c
function save(){
 const start=Math.floor((n-1)/cap)*cap
 fs.writeFileSync(path.join(out,start+'-'+(n-1)+'.jpg'),sheet.toBuffer('image/jpeg',95))
}
ffmpeg.stdout.on('data',chunk=>{
 buf=Buffer.concat([buf,chunk])
 while(buf.length>=4*w*h){
 const i=n%cap
 if(!i){sheet=createCanvas(w*cols,(h+14)*rows);c=sheet.getContext('2d');c.fillStyle='#151515';c.fillRect(0,0,sheet.width,sheet.height);c.fillStyle='#fff';c.font='11px Arial'}
 const x=i%cols*w,y=Math.floor(i/cols)*(h+14)
 c.putImageData(new ImageData(new Uint8ClampedArray(buf.subarray(0,4*w*h)),w,h),x,y)
 c.fillText(String(n),x+2,y+h+11)
 buf=buf.subarray(4*w*h);n++;if(n%cap===0)save()
 }
})
ffmpeg.on('close',code=>{
 if(code||!n||buf.length)throw Error('Неполный экспорт')
 if(n%cap)save()
 console.log('Frames:',n,'0–'+(n-1))
})

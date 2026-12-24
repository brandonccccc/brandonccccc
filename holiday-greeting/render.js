// 사용법: node render.js [출력.mp4]   |   node render.js --still 2.5 8 13 (장면 확인용 JPG)
const {chromium}=require('playwright'),{spawn}=require('child_process'),fs=require('fs'),path=require('path'),os=require('os');
const FPS=30,DUR=30,WORKERS=4,a=process.argv.slice(2);
(async()=>{
 const b=await chromium.launch({args:['--allow-file-access-from-files']});
 const open=async()=>{const p=await b.newPage();p.on('pageerror',e=>{throw e});await p.goto('file://'+path.join(__dirname,'scene.html'));await p.evaluate(()=>ready);return p};
 const shot=async(p,t)=>Buffer.from(await p.evaluate(t=>{draw(t);return document.getElementById('c').toDataURL('image/jpeg',.95).split(',')[1]},t),'base64');
 if(a[0]==='--still'){const d=process.env.OUT||os.tmpdir(),p=await open();for(const t of a.slice(1))fs.writeFileSync(path.join(d,`still-${t}.jpg`),await shot(p,+t));await b.close();return}
 const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',FPS,'-c:v','mjpeg','-i','-','-i',path.join(__dirname,'music.wav'),
  '-vf','scale=out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','19','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
  '-c:a','aac','-b:a','192k','-t',DUR,'-movflags','+faststart',a[0]||path.join(__dirname,'holiday-greeting.mp4')],{stdio:['pipe','inherit','inherit']});
 const done=new Promise((r,j)=>ff.on('close',c=>c?j(Error('ffmpeg '+c)):r()));
 const ps=await Promise.all(Array.from({length:WORKERS},open));
 for(let f=0;f<FPS*DUR;f+=WORKERS){const imgs=await Promise.all(ps.map((p,i)=>shot(p,(f+i)/FPS)));for(const i of imgs)if(!ff.stdin.write(i))await new Promise(r=>ff.stdin.once('drain',r))}
 ff.stdin.end();await done;await b.close();
})().catch(e=>{console.error(e);process.exit(1)});

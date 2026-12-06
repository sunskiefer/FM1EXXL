// Run: node tools/latency.js <firmware.rfm1> <name>  (prints one JSON line; see docs/LATENCY.md)
// FM1EXXL latency probe: boots one FM-1 firmware (.rfm1, the same code the .fm1x engines are built from) the way the
// plugin does, runs it in 128-frame blocks at 44.1 kHz, sends a MIDI note at a block start (where the plugin delivers the
// track's MIDI), and counts the samples until the sound starts.
const fs=require('fs');
function boot(f){
 const mod=new WebAssembly.Module(fs.readFileSync(f)); let inst;
 const wasi={fd_write:(fd,iov,n,pn)=>{const dv=new DataView(inst.exports.memory.buffer);let t=0;for(let i=0;i<n;i++)t+=dv.getUint32(iov+8*i+4,true);dv.setUint32(pn,t,true);return 0;},fd_read:()=>8,fd_close:()=>0,fd_seek:()=>70};
 const imp={}; for(const i of WebAssembly.Module.imports(mod)){imp[i.module]=imp[i.module]||{};imp[i.module][i.name]=wasi[i.name]||(()=>0);}
 inst=new WebAssembly.Instance(mod,imp); const x=inst.exports; const dv=()=>new DataView(x.memory.buffer),u8=()=>new Uint8Array(x.memory.buffer);
 x._initialize(); const L=[];for(let i=0;i<34;i++)L.push(x.rfm1_layout(i));
 const d=x.rfm1_get(6); const panel=dv().getInt32(d+L[30],true);
 const s="fm1core:staged\0"; const a=x.rfm1_alloc(s.length); u8().set(Buffer.from(s),a);
 x.rfm1_flash_stage(0,0); x.rfm1_options(a,0,0,1); x.rfm1_boot_options(-1,0,-1); u8()[panel+L[16]]=2; x.rfm1_init(0); dv().setInt32(panel+L[6],768,true);
 const pcm=x.rfm1_alloc(512); let gen=0,ms=0;
 const block=()=>{gen+=128;const until=Math.floor(gen*1000/44100);while(ms<=until){const m=ms++;x.rfm1_tick(m);(m%15?x.rfm1_idle:x.rfm1_frame)();}x.rfm1_audio(pcm,128);
   const v=new Int16Array(x.memory.buffer,pcm,256);return Array.from(v);};
 const midi=(st,d1,d2)=>x.rfm1_midi_in((st>>4)|(st<<8)|(d1<<16)|(d2<<24));
 return {block,midi,halted:()=>x.rfm1_halted&&x.rfm1_halted()};
}
function peak(b){let p=0;for(const v of b){const a=Math.abs(v);if(a>p)p=a;}return p;}
// two copies booted the same way run in step; only one gets the note. The firmwares are deterministic, so the first
// sample where the two differ is the moment the note is heard: this works for firmwares that play or drone on their own too.
function measure(f,note,tries){
 const res=[];
 for(let t=0;t<tries;t++){
   const A=boot(f),B=boot(f);
   const pre=690+t*7;                          // 2 s settle, then a different point of the 1 ms tick each try
   for(let i=0;i<pre;i++){A.block();B.block();}
   B.midi(0x90,note,110);
   let n=-1;
   for(let b=0;b<345&&n<0;b++){const x=A.block(),y=B.block();for(let i=0;i<256;i++){if(Math.abs(x[i]-y[i])>8){n=b*128+(i>>1);break;}}}
   res.push(n);
 }
 return res;
}
function cpu(f){const e=boot(f);for(let i=0;i<345;i++)e.block();const t0=process.hrtime.bigint();for(let i=0;i<689;i++)e.block();return Number(process.hrtime.bigint()-t0)/1000/689;}
const [f,name]=process.argv.slice(2);
try{
 let note=60, r=measure(f,60,4);
 if(r.every(v=>v<0)){note=36;r=measure(f,36,4);}
 const ok=r.filter(v=>v>=0);
 console.log(JSON.stringify({name,note,samples:r,min:ok.length?Math.min(...ok):-1,max:ok.length?Math.max(...ok):-1,us:Math.round(cpu(f))}));
}catch(e){console.log(JSON.stringify({name,err:e.message}));}

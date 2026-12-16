// strip labels, hair, tube, ovary and glands from the Geneva female drawing and recolour it -> female-base.svg
const {chromium}=require(process.env.PW);const fs=require('fs');
(async()=>{const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
const p=await b.newPage({viewport:{width:1600,height:1100}});
await p.setContent('<body style="margin:0">'+fs.readFileSync(__dirname+'/../../commons/geneva-female-sagittal.svg','utf8').replace(/<\?xml[^>]*>/,'')+'</body>');
const out=await p.evaluate(()=>{const svg=document.querySelector('svg');
const E=[...svg.querySelectorAll('path,line,rect,polygon,polyline,ellipse,circle,image,text')].filter(e=>!e.closest('defs')&&!e.closest('clipPath'));
const hide=new Set([35,36,37,38,39,40,54,55,56,65,66,67,68,69,70,71,72,79,80,81,82,63,64]);const log=[];
const fill={26:null,29:'#F3E9D2',31:'#F3E9D2',33:'#CB7F79',43:'#DDA596',47:'#D68C85',49:'#E9B7AE',75:'#F3E9D2'};
const im={22:'warmskin',24:'warm',52:'lum',73:'bone',83:'wall',86:'bowel'};
E.forEach((e,i)=>{ if(i<22||i>88||hide.has(i)){e.remove();return}
 e.setAttribute('data-i',i); const c=getComputedStyle(e);
 if(c.stroke!=='none')e.style.stroke='#4A3A38';
 if(fill[i])e.style.fill=fill[i]; else if(c.fill==='rgb(29, 29, 27)'&&e.tagName!=='image')e.style.fill='#4A3A38';
 if(im[i])e.setAttribute('filter',`url(#${im[i]})`);
 if(i===53)log.push(e.getAttribute('d').slice(0,3000));
});
const gs=(id,cs)=>svg.querySelectorAll('#'+id+' stop').forEach((s,k,a)=>s.setAttribute('stop-color',cs[Math.round(k/(a.length-1)*(cs.length-1))]));
gs('r',['#D07F76','#D48A80','#DB9A8E']);gs('u',['#E0AC9C','#CF9383']);
svg.querySelectorAll('title,desc,metadata,sodipodi\\:namedview').forEach(e=>e.remove());
return [svg.outerHTML,log]});
fs.writeFileSync(__dirname+'/tmp/base-raw.svg',out[0]);console.log(out[1].join('\n'));await b.close()})()

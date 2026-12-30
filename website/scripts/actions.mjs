import fs from 'node:fs';
import {createHash} from 'node:crypto';
const project='Hexus-Tech/Python-for-Finance';
const slug=s=>s.split('/').map(encodeURIComponent).join('/');
const sha=b=>createHash('sha256').update(b).digest('hex');
const revision='2cbf66c0cab410d3f4d9cab9e6fdbf66a8306236';
if(process.env.PFF_SOURCE_REVISION && process.env.PFF_SOURCE_REVISION!==revision)
 throw Error('Unexpected source revision');
const pinnedData='591e741104831bf384e97c765f1dbac55fd2b8dd';
const dataRev=process.env.PFF_DATA_REVISION;
if(dataRev && dataRev!==pinnedData)throw Error('Unexpected data revision');
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const colab=read('colab.json'), datasets=read('../book/datasets.json');
if(Object.keys(colab).length!==60||new Set(Object.values(colab)).size!==60)throw Error('Expected 60 distinct Colab IDs');
async function verified(rev,file){
 if(!/^[a-f0-9]{40}$/.test(rev))throw Error('Specify an immutable release commit');
 const url='https://raw.githubusercontent.com/'+project+'/'+rev+'/'+slug(file);
 const response=await fetch(url,{redirect:'error',credentials:'omit',signal:AbortSignal.timeout(30000)});
 if(!response.ok || sha(Buffer.from(await response.arrayBuffer()))!==sha(fs.readFileSync('../'+file)))
   throw Error('Unverified public file: '+file);
 return url;
}
export async function actions(row){
 const url=colab[row.path];
 if(!/^https:\/\/colab\.research\.google\.com\/drive\/[\w-]+$/.test(url))throw Error('No Colab ID for '+row.path);
 const file='book/'+row.path;
 const intro='<div class="book-actions"><a class="colab" href="'+url+'" target="_blank" rel="noopener noreferrer">Open in Colab</a>';
 if(sha(fs.readFileSync('../'+file))!==row.sourceSha256)
   throw Error('Notebook differs from the verified GitHub source: '+file);
 if(process.env.PFF_SOURCE_REVISION)await verified(revision,file);
 const source='<a class="source" href="https://github.com/'+project+'/blob/'+revision+'/'+slug(file)+'">View Source Code</a>';
 const projectNo=row.title.match(/^Milestone Project (\d+)\./)?.[1];
 let notice='';
 if(projectNo){
  const name=Object.keys(datasets).find(n=>n.startsWith('milestone-'+projectNo+'-'));
  if(!name || datasets[name].sha256!==sha(fs.readFileSync('../book/data/'+name)))throw Error('Unexpected project dataset');
  const text=read('../'+file).cells.map(c=>[c.source].flat().join('')).join('\n');
  const pin=text.match(/^DATA_REVISION = (None|"[a-f0-9]{40}")$/m)?.[1];
  if(pin!==JSON.stringify(pinnedData) ||
     !text.includes('DATA_FILE = "'+name+'"') ||
     !text.includes('DATA_SHA256 = "'+datasets[name].sha256+'"') ||
     !text.includes('DATA_BYTES = '+datasets[name].bytes+'\n'))
    throw Error('Notebook and catalog disagree: '+file);
  if(dataRev)await verified(dataRev,'book/data/'+name);
  const notes=[...text.matchAll(/^> \*\*Running in Colab\?\*\* (.+)$/gm)];
  if(notes.length!==1 || notes[0][1].includes('until a verified'))throw Error('Check setup note: '+file);
  notice='<p class="run-note"><strong>Running in Colab?</strong> '+notes[0][1].replaceAll('&','&amp;').replaceAll('<','&lt;')+'</p>';
 }
 return intro+source+'</div>'+notice;
}

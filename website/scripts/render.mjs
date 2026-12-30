import {actions} from './actions.mjs';
import {displayOutputs} from './outputs.mjs';
import fs from 'node:fs';
import path from 'node:path';
import {Marked} from 'marked';
import markedKatex from 'marked-katex-extension';
import Prism from 'prismjs';
import 'prismjs/components/prism-python.js';
import sanitize from 'sanitize-html';

const base=process.env.BASE_URL || '/';
if (!/^\/(?:[\w.-]+\/)*$/.test(base)) throw Error('BASE_URL must start and end with /');
const read=file=>JSON.parse(fs.readFileSync(file,'utf8'));
const order=read('reading-order.json');
const paths=new Map(order.map(x=>[x.path,base+x.route]));
const asText=v=>Array.isArray(v)?v.join(''):v||'';
const esc=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const sidebar=[];
let category, pictures=0, cells=0, outputs=0, links=0;
for(const dir of ['docs','static/generated']) fs.mkdirSync(dir,{recursive:true});
if (paths.size!==order.length || new Set(paths.values()).size!==order.length) throw Error('Repeated page');
for(const [n,row] of order.entries()){
 const id='u'+String(n).padStart(2,'0');
 const nb=read('../book/'+row.path);
 const folder=path.posix.dirname(row.path);
 const title=row.title==='Start Here'?path.posix.basename(folder).replace(' Section - ',' · '):row.title;
 if (row.title==='Start Here'){
   category={type:'category',label:title,link:{type:'doc',id},items:[]};
   sidebar.push(category);
 } else if (/^(Chapter|Milestone Project|Case Study) \d/.test(title)) category.items.push(id);
 else sidebar.push(id);
 let toolbar=nb.cells.some(c=>c.cell_type==='code')?await actions(row):'';
 const parts=[''];
 const add=s=>{parts[parts.length-1]+=s};
 const mdx=['---','id: '+id,'title: '+JSON.stringify(title),'slug: /'+row.route,'hide_title: true','---',
   "import Lesson from '@site/src/components/Lesson';","import parts from './"+id+".json';",'','<Lesson html={parts[0]} />',''];
 let attachment={},imageNo=0,solution=false;
 function image(data){
   const mime=Object.keys(data||{}).find(k=>['image/png','image/jpeg','image/webp'].includes(k));
   if(!mime)throw Error('Missing image in '+row.path+' '+Object.keys(data||{}));
   const name='generated/'+id+'-'+(++imageNo)+'.'+mime.split('/')[1];
   fs.writeFileSync('static/'+name,Buffer.from(asText(data[mime]),'base64'));
   pictures++; return base+name;
 }
 function url(href){
   if(href.startsWith('attachment:'))return image(attachment[decodeURIComponent(href.slice(11))]);
   if(href.startsWith('#'))return '#'+decodeURIComponent(href.slice(1)).toLowerCase().replace(/[^\p{Letter}\p{Number}_-]/gu,'');
   if(/^(?:https?:|mailto:)/i.test(href))return href;
   const [file,anchor]=href.split('#');
   const key=path.posix.normalize(path.posix.join(folder,decodeURIComponent(file)));
   if(paths.has(key)){links++;return paths.get(key)+(anchor?'#'+anchor:'')}
   if(/^assets\/licenses\/[\w.-]+\.txt$/.test(key)){
     fs.copyFileSync('../book/'+key,'static/generated/'+path.posix.basename(key));
     return base+'generated/'+path.posix.basename(key);
   }
   throw Error('Unresolved link '+href+' in '+title);
 }
 const md=new Marked({gfm:true},markedKatex({throwOnError:false,nonStandard:true,trust:false}),{renderer:{
   image({href,text}){
     const alt=esc(text.replaceAll('&#36;', '$'));
     const pic='<img loading="lazy" src="'+esc(url(href))+'" alt="'+alt+'"/>';
     if(!/^attachment:(?:step-[\w-]+|folder|conda|python|packages|open|balance)\.png$/.test(href))return pic;
     return '<button type="button" class="capture" aria-haspopup="dialog" aria-label="Enlarge screenshot: '+alt+'">'+pic+'<span>⤢ &nbsp; Enlarge screenshot</span></button>';
   },
   link({href,tokens}){return '<a href="'+esc(url(href))+'">'+this.parser.parseInline(tokens)+'</a>'},
   html({text}){return /^<\/?(?:sub|sup|br|kbd|mark|em|strong|details|summary)\s*\/?>$/i.test(text.trim())?text:esc(text)}
 }});

 const guide=row.route==='getting-started/';
 let lastTopic='',answers=0,headings=0;
 const close=()=>{if(solution)add('</details>');solution=false};
 function open(label,extra=''){
   close();
   add('<details class="answer"><summary>'+label+(extra?' <span class="topic">('+esc(extra)+')</span>':'')+'</summary>');
   solution=true;answers++;
 }
 function nativeTitle(line){
   mdx.push(line,'','<Lesson html={parts['+parts.length+']} />','');
   parts.push('');headings++;
 }
 function markdown(source){
   let buffer='';
   function flush(){if(buffer.trim())add(md.parse(buffer));buffer=''}
   // Marked keeps headings inside fenced code blocks in their code token.
   for(const token of md.lexer(source)){
     if(token.type==='paragraph' && /^\*\*Solution\*\*/i.test(token.raw)){
       flush();open('Solution',lastTopic);
       buffer+=token.raw.replace(/^\*\*Solution\*\*/i,'');continue;
     }
     if(token.type!=='heading'||token.depth===1){buffer+=token.raw;continue}
     flush();
     const label=token.text.trim(),level=token.depth;
     const practice=/^Practice [A-Z0-9]+\b/i.test(label);
     const sources=/^(?:Data|Project|Case|Technical|Model|Index|Source and technical|Mechanism and technical) references?\b|^Further reading\b|^Sources (?:and|for)\b/i.test(label);
     if(level===2||practice||sources)close();
     if(level===2||(guide&&level===3)){
       nativeTitle('#'.repeat(level)+' '+label);
       if(/^(?:Worked solutions?|Solutions and explanations)\b/i.test(label)){
         if(!/^### Solution \d+/m.test(source))open('Show worked steps');continue;
       }
       lastTopic=label;continue;
     }
     // Titles marking answers are visible and the computation stays optional.
     if(/^(?:Solution\b|(?:ABC machine|Transfer|Guided|Complete|State exercise|Practice \d+) solution\b|Weekly answer\b)/i.test(label)){
       if(label==='Solution')open('Solution',lastTopic);
       else open(md.parseInline(label));
       continue;
     }
     if(practice||/^\d+\.\s/.test(label))lastTopic=label;
     buffer+=token.raw;
   }
   flush();
 }
 for(const c of nb.cells){
   if(c.id==='pff-social')continue;
   cells++;
   let s=asText(c.source);
   if(c.cell_type==='markdown'){
     attachment=c.attachments||{};
     if (/^Chapter (7|22)\./.test(row.title)) s=s.replace(/\$(?=\d)/g,'&#36;');
     // The resampling illustration introduces the next topic before its heading.
     if(c.id==='c17-art-bootstrap')close();
     // Move the notebook's setup note beside the actions. Keep one copy.
     if(c===nb.cells[0] && /^(?:Chapter [78]|Case Study 2)\./.test(title)){
       let count=0;
       s=s.replace(/^> (\*\*(?:Running in Colab\?|Run locally in JupyterLab\.)\*\* .+)$/gm,(_,line)=>{
         count++;
         toolbar+='<p class="run-note">'+md.parseInline(line)+'</p>';
         return '';
       });
       if(count!==1)throw Error('Check the setup note for '+title);
     }
     if(/^Milestone Project /.test(row.title))s=s.replace(/^> \*\*Running in Colab\?\*\* .+$/gm,'');
     markdown(s);
   } else if(c.cell_type==='code'){
     // These practices lead straight into a worked code cell with no answer heading.
     if(/^(?:c17-(?:026|085|103|106)|c19-p[1-4]-reset)$/.test(c.id))
       open(c.id==='c17-106'?'Guided solution':'Solution',lastTopic);
     add('<pre class="code-cell" tabindex="0"><code>'+Prism.highlight(s,Prism.languages.python,'python')+'</code></pre>');
     let plot=0;
     for(const o of displayOutputs(c)){
       outputs++;
       if(o.output_type==='error')throw Error('Saved error '+row.path);
       if(o.data?.['image/png']){
         const alt=c.metadata.pff_charts?.[plot++]?.alt||c.metadata.edbook?.plot_alt;
         if(!alt?.trim())throw Error('Missing plot description '+c.id);
         const link=image(o.data);
         add('<button type="button" class="plot" aria-haspopup="dialog" aria-label="Enlarge chart: '+esc(alt)+'"><img loading="lazy" src="'+link+'" alt="'+esc(alt)+'"/><span>⤢ &nbsp; Enlarge chart</span></button>');
       }else if(o.data?.['text/html'])add('<div class="output">'+sanitize(asText(o.data['text/html']))+'</div>');
       else add('<pre class="output" tabindex="0">'+esc(asText(o.text||o.data?.['text/plain']))+'</pre>');
     }
   } else throw Error('Unknown cell type');
 }
 close();
 if(toolbar){
   if(!parts[0].includes('</h1>'))throw Error('Missing lesson title '+title);
   parts[0]=parts[0].replace('</h1>','</h1>'+toolbar);
 }
 if(nb.cells.some(c=>c.cell_type==='code')&&!answers)throw Error('Missing solutions in '+title);
 if(!headings&&row.title!=='Glossary')console.warn('No headings:',title);
 fs.writeFileSync('docs/'+id+'.json',JSON.stringify(parts));
 fs.writeFileSync('docs/'+id+'.mdx',mdx.join('\n'));
}
fs.writeFileSync('sidebars.json',JSON.stringify({book:sidebar},null,2));
console.log({pages:order.length, cells, pictures, outputs, links});

import {readFileSync,existsSync} from 'node:fs';
import assert from 'node:assert/strict';
import {displayOutputs} from './outputs.mjs';
const read=file=>readFileSync(file,'utf8');
const pages=JSON.parse(read('reading-order.json'));
const base=process.env.BASE_URL || '/';
const routes=new Set(pages.map(p=>base+p.route));
let cells=0, images=0, links=0, math=0, results=0, pagesWithCode=0;
assert.equal(routes.size,pages.length);
for(const row of pages){
 const nb=JSON.parse(read('../book/'+row.path));
 const html=read('build/'+row.route+'index.html');
 assert(html.includes('<article'),row.path);
 assert(!html.includes('katex-error'),row.path);
 assert(!html.includes('attachment:'),row.path);
 const target=JSON.parse(read('colab.json'))[row.path];
 assert(!html.includes('Reader software'));
 assert.equal((html.match(/class="book-actions"/g)||[]).length,target?1:0,row.path);
 if(target)assert(html.includes('href="'+target+'"') && html.includes('View Source Code'),row.path);
 else assert(!html.includes('View Source Code')&&!html.includes('Open in Colab'),row.path);
 assert(html.includes('Voice of the Creator') && html.includes('Buy Me a Coffee'));
 assert.equal(nb.cells.filter(c=>c.id==='pff-social').length,1);
 const code=nb.cells.filter(c=>c.cell_type==='code');
 if(code.length)pagesWithCode++;
 cells+=nb.cells.length-1;
 const content=html.split('<article')[1].split('</article>')[0];
 assert.equal((content.match(/class="code-cell"/g)||[]).length,code.length,row.path);
 const outputs=code.flatMap(displayOutputs);
 const plots=outputs.filter(o=>o.data?.['image/png']).length;
 assert.equal((content.match(/class="output"/g)||[]).length+plots,outputs.length,row.path);
 results+=outputs.length;
 const anchorIds=new Set([...html.matchAll(/\sid="([^"]+)"/g)].map(m=>m[1]));
 for(const [,target] of content.matchAll(/href="#([^"]+)"/g))assert(anchorIds.has(decodeURIComponent(target)),row.path+' #'+target);
 if(code.length)assert(content.includes('<details class="answer">'),row.path);
 assert(!/<pre class="output"[^>]*>\s*<\/pre>/.test(content),row.path);
 assert(!content.includes('Plot from cell '),row.path);
 assert.equal((content.match(/class="plot"/g)||[]).length,plots,row.path);
 const heads=nb.cells.filter(c=>c.cell_type==='markdown').flatMap(c=>([].concat(c.source).join('').match(/^## [^\n]+/gm)||[]));
 assert.equal((content.match(/<h2\b[^>]*\sid="/g)||[]).length,heads.length,row.path);
 assert(!/<details\b(?:(?!<\/details>)[\s\S])*?<h2\b/.test(content),row.path);
 const imgs=[...content.matchAll(/<img [^>]*src="([^"]+)"/g)];
 assert.equal(imgs.length,nb.cells.filter(c=>c.id!=='pff-social').reduce((sum,c)=>sum+Object.keys(c.attachments||{}).length,0)+plots,row.path);
 for(const [,src] of imgs){
   assert(src.startsWith(base+'generated/') && existsSync('build/'+src.slice(base.length)),src); images++;
 }
 for(const [,href] of html.matchAll(/<a [^>]*href="([^"]+)"/g)){
   if(!href.startsWith('/'))continue;
   const target=href.split('#')[0];
   assert(routes.has(target)||(target.startsWith(base+'generated/')&&existsSync('build/'+target.slice(base.length))),row.path+' '+href); links++;
 }
 math+=(content.match(/<annotation encoding="application\/x-tex">/g)||[]).length;
}
assert.equal(pages.length,75);assert.equal(pagesWithCode,60);
console.log({pages:pages.length,pagesWithCode,cells,images,results,links,math});

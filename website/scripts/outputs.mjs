// A print can arrive as several stream messages, including a separate newline.
export function displayOutputs(cell) {
 const groups=[];
 for (const o of cell.outputs||[]) {
   const prev=groups.at(-1);
   if(o.output_type!=='stream'){groups.push(o);continue}
   const text=Array.isArray(o.text)?o.text.join(''):o.text;
   if(prev?.output_type==='stream' && prev.name===o.name) prev.text+=text;
   else groups.push({...o,text});
 }
 return groups.filter(o=>o.output_type!=='stream'||o.text.trim());
}

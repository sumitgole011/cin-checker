const $=id=>document.getElementById(id);let lastText='';
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
async function post(url,body){const r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});return r.json();}
function render(r){
 let h=`<p class="verdict ${r.valid?'ok':'bad'}">${r.valid?'✓ Valid CIN format':'✗ Invalid CIN'} <span class="mono">${esc(r.cin)}</span></p>`;
 if(r.summary)h+=`<p>${esc(r.summary)}</p>`;
 if(r.errors.length){h+='<p><strong>Problems found:</strong></p>';r.errors.forEach(e=>h+=`<p class="err">• ${esc(e)}</p>`);}
 r.warnings.forEach(e=>h+=`<p class="warn">• ${esc(e)}</p>`);
 h+='<table><tr><th>Segment</th><th>Value</th><th>Meaning</th><th></th></tr>';
 r.segments.forEach(s=>h+=`<tr><td>${esc(s.name)}</td><td class="mono">${esc(s.value)}</td><td>${esc(s.meaning)}</td><td>${s.ok?'✓':'✗'}</td></tr>`);
 return h+'</table><p class="note">'+esc(r.disclaimer||'')+'</p>';}
async function check(){const v=$('cin').value.trim();if(!v)return;
 const r=await post('/api/check',{cin:v});$('result').innerHTML=r.error?`<p class="err">${esc(r.error)}</p>`:render(r);
 lastText=r.valid?`${r.cin} — ${r.summary}`:`${r.cin} — invalid: ${r.errors.join(' ')}`;}
$('check').onclick=check;$('cin').addEventListener('keydown',e=>{if(e.key==='Enter')check();});
document.querySelectorAll('.chip').forEach(c=>c.onclick=()=>{$('cin').value=c.dataset.cin;check();});
$('batchBtn').onclick=async()=>{const r=await post('/api/batch',{text:$('batch').value});
 if(r.error){$('batchResult').innerHTML=`<p class="err">${esc(r.error)}</p>`;return;}
 let h=`<p class="verdict">${r.valid_count}/${r.total} valid</p><table><tr><th>CIN</th><th>Result</th><th>Decoded / reason</th></tr>`;
 r.results.forEach(x=>h+=`<tr><td class="mono">${esc(x.cin||x.input)}</td><td class="${x.valid?'ok':'bad'}">${x.valid?'✓ Valid':'✗ Invalid'}</td><td>${esc(x.valid?x.summary:x.errors.join(' '))}</td></tr>`);
 $('batchResult').innerHTML=h+'</table>';
 lastText=r.results.map(x=>`${x.cin}\t${x.valid?'VALID':'INVALID'}\t${x.valid?x.summary:x.errors.join(' ')}`).join('\n');};
$('copyBtn').onclick=async()=>{if(lastText){await navigator.clipboard.writeText(lastText);$('copyBtn').textContent='Copied ✓';setTimeout(()=>$('copyBtn').textContent='Copy results',1500);}};

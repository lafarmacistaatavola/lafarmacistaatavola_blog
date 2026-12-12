// Copertine disegnate (nessuna foto), ognuna con il suo fondo colorato
const CBG={glutine:"var(--sun-soft)",keto:"var(--tomato-soft)",pane:"var(--sun-soft)",sole:"var(--sky-soft)",agrume:"var(--leaf-soft)",etichetta:"var(--sky-soft)",croce:"var(--leaf-soft)",foglia:"var(--sun-soft)"};
function cover(kind){
 const A="var(--accent)",B="var(--accent-2)";
 const shapes={
  glutine:`<g transform="translate(200 60)">${[0,1,2,3,4].map(i=>`<ellipse cx="0" cy="${i*16}" rx="9" ry="14" fill="${A}" opacity=".85" transform="rotate(-28 0 ${i*16}) translate(-10 0)"/><ellipse cx="0" cy="${i*16}" rx="9" ry="14" fill="${A}" opacity=".6" transform="rotate(28 0 ${i*16}) translate(10 0)"/>`).join("")}<rect x="-2" y="70" width="4" height="70" fill="${A}"/></g><line x1="140" y1="40" x2="260" y2="170" stroke="${B}" stroke-width="10" stroke-linecap="round"/>`,
  keto:`<circle cx="200" cy="105" r="60" fill="none" stroke="${A}" stroke-width="10"/><path d="M200 105 L200 45 A60 60 0 0 1 252 135 Z" fill="${B}" opacity=".85"/><path d="M200 105 L252 135 A60 60 0 0 1 160 150 Z" fill="${A}" opacity=".55"/>`,
  pane:`<path d="M120 140 Q120 70 200 70 Q280 70 280 140 Z" fill="${B}" opacity=".8"/><path d="M160 100 l20 -14 M195 98 l20 -14 M230 100 l20 -14" stroke="var(--surface)" stroke-width="6" stroke-linecap="round"/><circle cx="300" cy="50" r="18" fill="${A}" opacity=".5"/>`,
  sole:`<circle cx="200" cy="100" r="38" fill="${B}"/>${[...Array(12)].map((_,i)=>{const a=i*Math.PI/6;return `<line x1="${200+50*Math.cos(a)}" y1="${100+50*Math.sin(a)}" x2="${200+70*Math.cos(a)}" y2="${100+70*Math.sin(a)}" stroke="${B}" stroke-width="6" stroke-linecap="round"/>`}).join("")}`,
  agrume:`<circle cx="190" cy="105" r="62" fill="${B}" opacity=".8"/>${[...Array(8)].map((_,i)=>{const a=i*Math.PI/4;return `<line x1="190" y1="105" x2="${190+52*Math.cos(a)}" y2="${105+52*Math.sin(a)}" stroke="var(--surface)" stroke-width="4"/>`}).join("")}<rect x="262" y="70" width="44" height="70" rx="10" fill="${A}"/><rect x="262" y="96" width="44" height="14" fill="var(--surface)" opacity=".7"/>`,
  etichetta:`<rect x="140" y="40" width="120" height="130" rx="8" fill="var(--surface)" stroke="${A}" stroke-width="6"/>${[0,1,2,3,4].map(i=>`<rect x="158" y="${62+i*20}" width="${i%2?60:84}" height="8" rx="4" fill="${i==2?B:A}" opacity=".7"/>`).join("")}`,
  croce:`<rect x="182" y="45" width="36" height="120" rx="8" fill="${A}"/><rect x="140" y="87" width="120" height="36" rx="8" fill="${A}"/><circle cx="200" cy="105" r="11" fill="var(--tint)"/><path d="M282 150 q18 -28 36 0 z" fill="${B}" opacity=".85"/><rect x="292" y="150" width="16" height="10" fill="${B}" opacity=".85"/>`,
  foglia:`<path d="M140 160 Q150 60 270 50 Q260 150 140 160 Z" fill="${A}" opacity=".8"/><path d="M150 152 Q200 110 255 62" stroke="var(--surface)" stroke-width="5" fill="none"/>`
 };
 return `<svg viewBox="0 0 400 210" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect width="400" height="210" fill="${CBG[kind]||'var(--tint)'}"/>${shapes[kind]||""}</svg>`;
}
document.querySelectorAll("[data-cover]").forEach(el=>{
 el.innerHTML=cover(el.dataset.cover);
 // copertina larga dell'articolo: disegno intero al centro, fondo dello stesso colore ai lati
 if(el.classList.contains("post-cover")){el.style.background=CBG[el.dataset.cover]||"var(--tint)";el.firstChild.setAttribute("preserveAspectRatio","xMidYMid meet");}
});

// Archivio: filtro per formato
document.querySelectorAll("[data-fmt-filter]").forEach(b=>b.addEventListener("click",()=>{
 const on=b.getAttribute("aria-pressed")!=="true";
 document.querySelectorAll("[data-fmt-filter]").forEach(x=>x.setAttribute("aria-pressed",x===b&&on));
 document.querySelectorAll("[data-fmt]").forEach(c=>c.hidden=on&&c.dataset.fmt!==b.dataset.fmtFilter);
}));

// Condividi: copia il link della pagina
document.querySelectorAll("[data-share]").forEach(b=>b.addEventListener("click",async()=>{
 const ok=b.parentElement.querySelector("[data-share-ok]");
 try{await navigator.clipboard.writeText(location.href);ok.textContent="Link copiato.";}catch(e){ok.textContent="Copia il link dalla barra degli indirizzi.";}
 ok.hidden=false;
}));

// Newsletter: invia a Brevo restando sulla pagina; se la richiesta non parte, invio normale del modulo
document.querySelectorAll("form.nl[action]").forEach(f=>f.addEventListener("submit",async ev=>{
 ev.preventDefault();
 const msg=f.parentElement.querySelector("[data-nl-msg]"), btn=f.querySelector("button");
 btn.disabled=true;
 try{
  const r=await fetch(f.action+(f.action.includes("?")?"&":"?")+"isAjax=1",{method:"POST",body:new FormData(f)});
  const j=await r.json();
  msg.textContent=j.success?"Fatto! Ti ho mandato un'email: clicca il link per confermare l'iscrizione.":(j.message||"Qualcosa non ha funzionato. Riprova tra poco.");
  msg.hidden=false; if(j.success) f.hidden=true;
 }catch(e){f.submit();}
 finally{btn.disabled=false;}
}));

(()=>{
'use strict';
// Keep the final three words of prose together, including inline links.
document.querySelectorAll('.faculty-profile p:not(.profile-links),.home-columns article p,.join p,.page-intro').forEach(p=>{
 const text=p.textContent,words=[...text.matchAll(/\S+/g)];
 if(words.length<5)return;
 const start=words[words.length-3].index;
 if(text.slice(start).trim().length>34)return;
 const walker=document.createTreeWalker(p,NodeFilter.SHOW_TEXT);let node,offset=0;
 while((node=walker.nextNode())){
  if(offset+node.length>start){
   const range=document.createRange();range.setStart(node,start-offset);range.setEnd(p,p.childNodes.length);
   const span=document.createElement('span');span.className='prose-ending';span.append(range.extractContents());range.insertNode(span);break;
  }offset+=node.length;
 }
});
const search=document.querySelector('#paper-search');
if(search){
 const tools=document.querySelector('.publication-tools'),year=document.querySelector('#paper-year'),status=document.querySelector('#filter-status');
 const entries=[...document.querySelectorAll('.publication-entry')],headings=[...document.querySelectorAll('.year')];
 const searchable=entries.map(entry=>({entry,text:entry.textContent.toLocaleLowerCase()}));
 const initial=new URLSearchParams(location.search);
 search.value=initial.get('q')||'';
 if([...year.options].some(o=>o.value===initial.get('year')))year.value=initial.get('year');
 const filter=()=>{
  const terms=search.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);let count=0;
  searchable.forEach(({entry,text})=>{entry.hidden=!(terms.every(term=>text.includes(term))&&(!year.value||entry.dataset.year===year.value));if(!entry.hidden)count++;});
  headings.forEach(heading=>{heading.hidden=!entries.some(e=>!e.hidden&&e.dataset.year===heading.textContent.trim());});
  status.textContent=count?`${count} of ${entries.length} publications`:'No matching publications. Try another search or clear the filters.';
 };
 tools.hidden=false;search.addEventListener('input',filter);year.addEventListener('change',filter);
 document.querySelector('#clear-filters').addEventListener('click',()=>{search.value='';year.value='';filter();search.focus();});filter();
}
const copy=document.querySelector('.copy-email');
if(copy)copy.addEventListener('click',async()=>{
 const status=document.querySelector('.copy-status');
 try{await navigator.clipboard.writeText(copy.dataset.email);copy.textContent='Email copied ✓';status.textContent='Email address copied to clipboard.';setTimeout(()=>{copy.textContent='Copy email ⧉';},2500);}
 catch{status.classList.remove('sr-only');status.textContent=copy.dataset.email;}
});
const top=document.querySelector('.back-top');
if(top){const update=()=>{top.hidden=scrollY<550;};addEventListener('scroll',update,{passive:true});update();top.addEventListener('click',()=>{scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});document.querySelector('nav a')?.focus({preventScroll:true});});}
})();

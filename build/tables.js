<script>
(function(){
  const q=document.getElementById('q'),qn=document.getElementById('qn'),rows=[...document.querySelectorAll('#tf tbody tr')];
  q.addEventListener('input',()=>{const v=q.value.trim().toLowerCase();let n=0;
    rows.forEach(r=>{const hit=!v||r.textContent.toLowerCase().includes(v)||[...r.querySelectorAll('abbr')].some(a=>a.title.toLowerCase().includes(v));r.hidden=!hit;if(hit)n++;});
    qn.textContent=n+(n===1?' flight':' flights');});
  document.querySelectorAll('table').forEach(t=>{
    t.querySelectorAll('th').forEach((th,i)=>th.addEventListener('click',()=>{
      const asc=th.getAttribute('aria-sort')!=='ascending';
      t.querySelectorAll('th').forEach(h=>h.removeAttribute('aria-sort'));th.setAttribute('aria-sort',asc?'ascending':'descending');
      const num=th.dataset.k==='n',tb=t.tBodies[0];
      const key=r=>{const c=r.cells[i];return c.dataset.s||c.textContent.trim();};
      [...tb.rows].sort((a,b)=>{let x=key(a),y=key(b);let c=num?(+x)-(+y):x.localeCompare(y,undefined,{numeric:true});return asc?c:-c;}).forEach(r=>tb.appendChild(r));
    }));
  });
})();
</script>
<script>
(function(){
  // Filter boxes: <input data-filter="tableId">, count in [data-count-for="tableId"]
  document.querySelectorAll('input[data-filter]').forEach(function(q){
    var t=document.getElementById(q.dataset.filter), rows=[].slice.call(t.tBodies[0].rows);
    var cnt=document.querySelector('[data-count-for="'+q.dataset.filter+'"]'), unit=cnt?cnt.dataset.unit:'rows';
    var only=document.querySelector('input[data-only-for="'+q.dataset.filter+'"]');
    function run(){
      var v=q.value.trim().toLowerCase(), n=0, o=only&&only.checked;
      rows.forEach(function(r){
        var hit=(!v||r.textContent.toLowerCase().indexOf(v)>-1||[].some.call(r.querySelectorAll('abbr'),function(a){return a.title.toLowerCase().indexOf(v)>-1;}))&&(!o||r.classList.contains('repeat'));
        r.hidden=!hit; if(hit)n++;
      });
      if(cnt)cnt.textContent=n+' '+unit;
    }
    q.addEventListener('input',run); if(only)only.addEventListener('change',run);
  });
  // Sortable tables
  document.querySelectorAll('table.sortable').forEach(function(t){
    [].forEach.call(t.tHead.rows[0].cells,function(th,i){
      th.tabIndex=0;
      function sort(){
        var asc=th.getAttribute('aria-sort')==='descending'||(!th.hasAttribute('aria-sort')&&th.dataset.k!=='n');
        [].forEach.call(t.tHead.rows[0].cells,function(h){h.removeAttribute('aria-sort');});
        th.setAttribute('aria-sort',asc?'ascending':'descending');
        var num=th.dataset.k==='n', tb=t.tBodies[0];
        function key(r){var c=r.cells[i];return c.dataset.s!==undefined?c.dataset.s:c.textContent.trim();}
        [].slice.call(tb.rows).sort(function(a,b){var x=key(a),y=key(b);var c=num?(+x)-(+y):x.localeCompare(y,undefined,{numeric:true});return asc?c:-c;}).forEach(function(r){tb.appendChild(r);});
      }
      th.addEventListener('click',sort);
      th.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();sort();}});
    });
  });
  // View switch: <div class="seg"><button data-view="id">
  document.querySelectorAll('.seg').forEach(function(g){
    var bs=[].slice.call(g.querySelectorAll('button[data-view]'));
    bs.forEach(function(b){b.addEventListener('click',function(){
      bs.forEach(function(x){var on=x===b;x.setAttribute('aria-pressed',on);document.getElementById(x.dataset.view).hidden=!on;});
    });});
  });
  // Routes map: click a route (map or table) to zoom to it
  var m=document.querySelector('.rmap');
  if(m){
    var svg=m.querySelector('svg'), W=1120, H=520, cur=[0,0,W,H], anim=0;
    var BB=JSON.parse(document.getElementById('bbox').textContent);
    var lbl=m.querySelector('.lbl'), btn=m.querySelector('.reset'), bar=m.querySelector('.mapbar');
    var circles=[].slice.call(svg.querySelectorAll('circle')), texts=[].slice.call(svg.querySelectorAll('text'));
    var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
    function apply(v){
      svg.setAttribute('viewBox',v.map(function(x){return x.toFixed(1);}).join(' '));
      var k=v[2]/W;
      circles.forEach(function(c){c.setAttribute('r',(c.dataset.r*Math.max(k,.12)).toFixed(2));});
      texts.forEach(function(t){t.setAttribute('font-size',(13*k).toFixed(2));t.setAttribute('x',(+t.dataset.x+t.dataset.dx*k).toFixed(1));t.setAttribute('y',(+t.dataset.y+t.dataset.dy*k).toFixed(1));});
    }
    function go(to){
      cancelAnimationFrame(anim); var from=cur.slice(), t0=performance.now(), d=reduce?1:650;
      function step(now){var p=Math.min(1,(now-t0)/d), e=p<.5?2*p*p:1-Math.pow(-2*p+2,2)/2;
        cur=from.map(function(f,i){return f+(to[i]-f)*e;}); apply(cur); if(p<1)anim=requestAnimationFrame(step);}
      anim=requestAnimationFrame(step);
    }
    function fit(b){
      var w=Math.max(b[2]-b[0],40), h=Math.max(b[3]-b[1],40), cx=(b[0]+b[2])/2, cy=(b[1]+b[3])/2;
      w*=1.5; h*=1.5; if(w/h>W/H)h=w*H/W; else w=h*W/H;
      return [cx-w/2,cy-h/2,w,h];
    }
    function select(id,scroll){
      [].forEach.call(document.querySelectorAll('[data-route].on'),function(e){e.classList.remove('on');});
      if(!id){m.classList.remove('sel'); bar.hidden=true; go([0,0,W,H]); return;}
      m.classList.add('sel'); bar.hidden=false;
      var p=svg.querySelector('path[data-route="'+id+'"]'); p.classList.add('on'); p.parentNode.appendChild(p);
      var row=document.querySelector('tr[data-route="'+id+'"]'); if(row){row.classList.add('on'); if(scroll)row.scrollIntoView({block:'nearest',behavior:reduce?'auto':'smooth'});}
      lbl.textContent=row?row.dataset.label:id;
      go(fit(BB[id]));
    }
    svg.addEventListener('click',function(e){var p=e.target.closest('path[data-route]'); if(p)select(p.dataset.route,true);});
    document.querySelectorAll('tr[data-route]').forEach(function(r){
      r.tabIndex=0;
      r.addEventListener('click',function(){select(r.dataset.route,false); m.scrollIntoView({block:'nearest',behavior:reduce?'auto':'smooth'});});
      r.addEventListener('keydown',function(e){if(e.key==='Enter'){select(r.dataset.route,false);}});
    });
    btn.addEventListener('click',function(){select(null);});
  }
})();
</script>

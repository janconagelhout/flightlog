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
  // Expandable airport lists (count button reveals the codes)
  document.querySelectorAll('button.cnt[aria-expanded]').forEach(function(btn){
    btn.addEventListener('click',function(){var open=btn.getAttribute('aria-expanded')!=='true';
      btn.setAttribute('aria-expanded',open); btn.parentNode.querySelector('.codes').hidden=!open;});
  });
  // ---- zoomable maps ----
  var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  function zoomer(m){
    var svg=m.querySelector('svg'), W=1120, H=520, cur=[0,0,W,H], anim=0;
    var circles=[].slice.call(svg.querySelectorAll('circle')), texts=[].slice.call(svg.querySelectorAll('text'));
    function apply(v){
      svg.setAttribute('viewBox',v.map(function(x){return x.toFixed(1);}).join(' '));
      var k=v[2]/W;
      circles.forEach(function(c){c.setAttribute('r',(c.dataset.r*Math.max(Math.sqrt(k)*.6,.08)*(k>=.99?1/.6:1)).toFixed(2));});
      texts.forEach(function(t){t.setAttribute('font-size',(13*k).toFixed(2));if(t.hasAttribute('stroke'))t.setAttribute('stroke-width',(3*k).toFixed(2));t.setAttribute('x',(+t.dataset.x+t.dataset.dx*k).toFixed(1));t.setAttribute('y',(+t.dataset.y+t.dataset.dy*k).toFixed(1));});
    }
    function go(to){
      cancelAnimationFrame(anim); var from=cur.slice(), t0=performance.now(), d=reduce?1:650;
      function step(now){var p=Math.min(1,(now-t0)/d), e=p<.5?2*p*p:1-Math.pow(-2*p+2,2)/2;
        cur=from.map(function(f,i){return f+(to[i]-f)*e;}); apply(cur); if(p<1)anim=requestAnimationFrame(step); else svg.style.touchAction=cur[2]<W-.5?'none':'pan-x pan-y';}
      anim=requestAnimationFrame(step);
    }
    function fit(b,minSize){
      var w=Math.max(b[2]-b[0],minSize||40), h=Math.max(b[3]-b[1],minSize||40), cx=(b[0]+b[2])/2, cy=(b[1]+b[3])/2;
      w*=1.5; h*=1.5; if(w/h>W/H)h=w*H/W; else w=h*W/H;
      return [cx-w/2,cy-h/2,w,h];
    }
    // Free zoom and pan, never closer than the zoom used for a single airport
    var MINW=fit([0,0,0,0],60)[2]/2; // a bit closer than the single-airport zoom
    function clamp(v){
      var w=Math.min(W,Math.max(MINW,v[2])), h=w*H/W;
      var x=Math.min(W-w,Math.max(0,v[0])), y=Math.min(H-h,Math.max(0,v[1]));
      return [x,y,w,h];
    }
    function setNow(v){cancelAnimationFrame(anim); cur=clamp(v); apply(cur); svg.style.touchAction=cur[2]<W-.5?'none':'pan-x pan-y';}
    function pt(cx,cy){var r=svg.getBoundingClientRect(); return [cur[0]+(cx-r.left)/r.width*cur[2], cur[1]+(cy-r.top)/r.height*cur[3]];}
    function zoomAt(f,cx,cy){var p=pt(cx,cy), w=Math.min(W,Math.max(MINW,cur[2]*f)), h=w*H/W, r=svg.getBoundingClientRect();
      setNow([p[0]-(cx-r.left)/r.width*w, p[1]-(cy-r.top)/r.height*h, w, h]);}
    svg.addEventListener('wheel',function(e){
      if(!e.ctrlKey&&!e.metaKey)return; // plain scrolling keeps scrolling the page; Ctrl/Cmd + scroll or a trackpad pinch zooms
      e.preventDefault(); zoomAt(Math.exp(e.deltaY*.01),e.clientX,e.clientY);
    },{passive:false});
    var ptrs={}, drag=null, moved=false;
    svg.addEventListener('pointerdown',function(e){
      ptrs[e.pointerId]=[e.clientX,e.clientY]; moved=false;
      var ids=Object.keys(ptrs);
      if(ids.length===2){var a=ptrs[ids[0]],b=ptrs[ids[1]]; drag={pinch:Math.hypot(a[0]-b[0],a[1]-b[1]),w:cur[2]};}
      else drag={x:e.clientX,y:e.clientY,v:cur.slice()};
    });
    svg.addEventListener('pointermove',function(e){
      if(!ptrs[e.pointerId]||!drag)return; ptrs[e.pointerId]=[e.clientX,e.clientY];
      var ids=Object.keys(ptrs);
      if(drag.pinch&&ids.length===2){var a=ptrs[ids[0]],b=ptrs[ids[1]], d=Math.hypot(a[0]-b[0],a[1]-b[1]);
        moved=true; zoomAt(drag.w*drag.pinch/d/cur[2],(a[0]+b[0])/2,(a[1]+b[1])/2); return;}
      if(drag.pinch||cur[2]>=W-.5)return;
      var dx=e.clientX-drag.x, dy=e.clientY-drag.y; if(Math.abs(dx)+Math.abs(dy)>4)moved=true;
      if(!moved)return;
      var r=svg.getBoundingClientRect(); setNow([drag.v[0]-dx/r.width*drag.v[2], drag.v[1]-dy/r.height*drag.v[3], drag.v[2], drag.v[3]]);
      svg.classList.add('panning');
    });
    function up(e){delete ptrs[e.pointerId]; if(!Object.keys(ptrs).length){drag=null; svg.classList.remove('panning');}}
    svg.addEventListener('pointerup',up); svg.addEventListener('pointercancel',up); svg.addEventListener('pointerleave',up);
    svg.addEventListener('click',function(e){if(moved){e.stopImmediatePropagation(); e.preventDefault(); moved=false;}},true);
    var zb=document.createElement('div'); zb.className='zoombtns';
    zb.innerHTML='<button type="button" aria-label="Zoom in">+</button><button type="button" aria-label="Zoom out">−</button>';
    m.appendChild(zb);
    function zbtn(f){var r=svg.getBoundingClientRect(); var from=cur.slice(); zoomAt(f,r.left+r.width/2,r.top+r.height/2); var to=cur.slice(); cur=from; go(to);}
    zb.children[0].addEventListener('click',function(){zbtn(.6);});
    zb.children[1].addEventListener('click',function(){zbtn(1/.6);});
    var bar=m.querySelector('.mapbar'), lbl=m.querySelector('.lbl');
    return {svg:svg, go:go, fit:fit, all:function(){go([0,0,W,H]);},
            show:function(text){if(!bar)return; bar.hidden=!text; if(text)lbl.textContent=text; m.classList.toggle('sel',!!text);},
            reset:m.querySelector('.reset')};
  }
  function clearOn(sel){[].forEach.call(document.querySelectorAll(sel),function(e){e.classList.remove('on');});}
  function bindRows(sel,fn){
    document.querySelectorAll(sel).forEach(function(r){
      r.tabIndex=0;
      r.addEventListener('click',function(e){if(e.target.closest('a,button'))return; fn(r);});
      r.addEventListener('keydown',function(e){if(e.key==='Enter')fn(r);});
    });
  }

  // Summary map: zoom and pan only
  var zm=document.querySelector('.zmap'); if(zm)zoomer(zm);

  // Routes map: click a route (map or table) to zoom to it
  var rm=document.querySelector('.rmap');
  if(rm){
    var Z=zoomer(rm), BB=JSON.parse(document.getElementById('bbox').textContent);
    function selectRoute(id,scroll){
      clearOn('[data-route].on');
      if(!id){Z.show(null); Z.all(); return;}
      var p=Z.svg.querySelector('path[data-route="'+id+'"]'); p.classList.add('on'); p.parentNode.appendChild(p);
      var row=document.querySelector('tr[data-route="'+id+'"]'); if(row){row.classList.add('on'); if(scroll)row.scrollIntoView({block:'nearest',behavior:reduce?'auto':'smooth'});}
      Z.show(row?row.dataset.label:id); Z.go(Z.fit(BB[id]));
    }
    Z.svg.addEventListener('click',function(e){var p=e.target.closest('path[data-route]'); if(p)selectRoute(p.dataset.route,true);});
    bindRows('tr[data-route]',function(r){selectRoute(r.dataset.route,false); rm.scrollIntoView({block:'nearest',behavior:reduce?'auto':'smooth'});});
    Z.reset.addEventListener('click',function(){selectRoute(null);});
  }

  // Airports map: click a pin or a row (airport or country) to zoom to it
  var am=document.querySelector('.amap');
  if(am){
    var ZA=zoomer(am), POS=JSON.parse(document.getElementById('appos').textContent);
    function selectAps(codes,text,row,scroll){
      clearOn('.amap .pin.on, tr[data-ap].on, tr[data-aps].on');
      if(!codes){ZA.show(null); ZA.all(); return;}
      var xs=[],ys=[];
      codes.forEach(function(c){var p=ZA.svg.querySelector('.pin[data-ap="'+c+'"]'); if(p){p.classList.add('on'); p.parentNode.appendChild(p);}
        if(POS[c]){xs.push(POS[c][0]); ys.push(POS[c][1]);}});
      if(row){row.classList.add('on'); if(scroll)row.scrollIntoView({block:'nearest',behavior:reduce?'auto':'smooth'});}
      ZA.show(text);
      ZA.go(ZA.fit([Math.min.apply(0,xs),Math.min.apply(0,ys),Math.max.apply(0,xs),Math.max.apply(0,ys)],60));
    }
    ZA.svg.addEventListener('click',function(e){
      var p=e.target.closest('.pin'); if(!p)return; var c=p.dataset.ap;
      var byCountry=!!document.querySelector('.view:not([hidden]) tr[data-aps]');
      var row=byCountry?[].filter.call(document.querySelectorAll('.view:not([hidden]) tr[data-aps]'),function(r){return r.dataset.aps.split(' ').indexOf(c)>-1;})[0]
                       :document.querySelector('tr[data-ap="'+c+'"]');
      if(byCountry&&row)selectAps(row.dataset.aps.split(' '),row.dataset.label,row,true);
      else selectAps([c],row?row.dataset.label:c,row,true);
    });
    bindRows('tr[data-ap]',function(r){selectAps([r.dataset.ap],r.dataset.label,r,false); am.scrollIntoView({block:'nearest',behavior:reduce?'auto':'smooth'});});
    document.querySelectorAll('tr[data-aps] .ctry').forEach(function(btn){
      btn.addEventListener('click',function(){var r=btn.closest('tr'); selectAps(r.dataset.aps.split(' '),r.dataset.label,r,false); am.scrollIntoView({block:'nearest',behavior:reduce?'auto':'smooth'});});
    });
    ZA.reset.addEventListener('click',function(){selectAps(null);});
  }
})();
</script>

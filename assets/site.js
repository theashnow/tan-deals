(function(){
  var KEY='tan_cc',DIS='tan_cc_dismiss';
  function get(k){try{return localStorage.getItem(k)}catch(e){return null}}
  function set(k,v){try{localStorage.setItem(k,v)}catch(e){}}
  var body=document.body,pageCc=body.getAttribute('data-cc')||'',pg=body.getAttribute('data-page')||'';
  var known=[].map.call(document.querySelectorAll('#ccPanel [data-cc]'),function(a){return a.getAttribute('data-cc')});
  var saved=get(KEY);if(known.indexOf(saved)<0)saved=null;

  /* a saved choice always wins: send returning visitors to their storefront */
  if(pg==='global'&&saved&&!/[?&]all/.test(location.search)){location.replace('/'+saved+'/');return}

  var h=document.getElementById('siteHeader'),pgr=document.getElementById('progress');
  function onScroll(){
    var y=window.scrollY||0;
    h.classList.toggle('scrolled',y>12);
    var max=document.documentElement.scrollHeight-window.innerHeight;
    pgr.style.transform='scaleX('+(max>0?Math.min(y/max,1):0)+')';
  }
  window.addEventListener('scroll',onScroll,{passive:true});onScroll();

  var mb=document.getElementById('menuBtn'),mn=document.getElementById('mobileNav');
  mb.addEventListener('click',function(){
    var open=mb.getAttribute('aria-expanded')==='true';
    mb.setAttribute('aria-expanded',String(!open));
    mn.classList.toggle('open',!open);
  });

  /* ---------- search (scoped to the current country) ---------- */
  var sp=document.getElementById('searchPanel'),si=document.getElementById('searchInput'),sl=document.getElementById('searchList'),data=null;
  function scope(){return pageCc||saved||''}
  function load(cb){
    if(data){cb();return}
    fetch('/assets/search.json').then(function(r){return r.json()}).then(function(d){data=d;cb()}).catch(function(){data=[];cb()});
  }
  function render(){
    var q=si.value.trim().toLowerCase(),sc=scope(),seen={};
    var items=(data||[]).filter(function(p){
      if(p.k&&sc&&p.k!==sc)return false;
      if(!sc&&p.k){if(seen[p.t])return false;seen[p.t]=1}
      return true;
    });
    var res=q?items.filter(function(p){
      var hay=(p.t+' '+p.b+' '+p.c+' '+p.s).toLowerCase();
      return q.split(/\s+/).every(function(w){return hay.indexOf(w)>-1});
    }):items;
    sl.innerHTML='';
    if(!res.length){sl.innerHTML='<li class="search-hint">No products found. Try another word.</li>';return}
    res.slice(0,8).forEach(function(p){
      var li=document.createElement('li'),a=document.createElement('a'),s=document.createElement('small');
      a.href=p.u;a.textContent=p.t;s.textContent=p.c;a.appendChild(s);li.appendChild(a);sl.appendChild(li);
    });
  }
  function openS(){closeC();sp.classList.add('open');load(render);setTimeout(function(){si.focus()},30)}
  function closeS(){sp.classList.remove('open')}
  document.getElementById('searchOpen').addEventListener('click',openS);
  si.addEventListener('input',render);
  sp.addEventListener('click',function(e){if(e.target===sp)closeS()});

  /* ---------- country sheet ---------- */
  var cp=document.getElementById('ccPanel'),cb=document.getElementById('ccBtn');
  function openC(){closeS();cp.classList.add('open');var a=cp.querySelector('a');if(a)setTimeout(function(){a.focus()},30)}
  function closeC(){cp.classList.remove('open')}
  cb.addEventListener('click',function(e){e.preventDefault();cp.classList.contains('open')?closeC():openC()});
  cp.addEventListener('click',function(e){if(e.target===cp)closeC()});
  document.addEventListener('click',function(e){
    var a=e.target.closest&&e.target.closest('[data-cc-pick]');
    if(a)set(KEY,a.getAttribute('data-cc'));
  });
  document.addEventListener('keydown',function(e){
    if(e.key==='Escape'){closeS();closeC()}
    var t=(e.target.tagName||'').toLowerCase();
    if(e.key==='/'&&t!=='input'&&t!=='textarea'){e.preventDefault();openS()}
  });

  /* ---------- "where to buy": put the visitor's country first ---------- */
  function prioritise(cc){
    var ul=document.getElementById('buyList');if(!ul||!cc)return;
    var li=ul.querySelector('li[data-cc="'+cc+'"]');
    if(li){li.classList.add('mine');ul.insertBefore(li,ul.firstChild)}
  }

  /* ---------- country suggestion (never overrides a saved choice) ---------- */
  function detect(cb){
    fetch('/assets/countries.json').then(function(r){return r.json()}).then(function(list){
      var tz='';try{tz=Intl.DateTimeFormat().resolvedOptions().timeZone||''}catch(e){}
      var hit=null;list.forEach(function(c){if((c.tz||[]).indexOf(tz)>-1)hit=c});
      if(!hit){
        var l=(navigator.languages&&navigator.languages[0])||navigator.language||'',m=(l.split('-')[1]||'').toUpperCase();
        if(m)list.forEach(function(c){if(c.iso===m)hit=c});
      }
      cb(hit);
    }).catch(function(){});
  }
  var want=saved||pageCc;
  prioritise(want);
  if(!saved){
    detect(function(hit){
      if(!hit)return;
      if(!want)prioritise(hit.cc);
      if(pg==='global'){
        var card=document.querySelector('.tag-card[data-cc="'+hit.cc+'"]');
        if(card){card.classList.add('suggested');var s=document.createElement('span');s.className='sug';s.textContent='Suggested for you';card.appendChild(s)}
        var n=document.getElementById('ccSuggest');
        if(n){n.hidden=false;n.textContent='It looks like you are in '+hit.name+'.'}
        return;
      }
      if(hit.cc===pageCc||get(DIS)||known.indexOf(hit.cc)<0)return;
      var bar=document.createElement('div');bar.className='suggest';
      bar.innerHTML='<div class="wrap"><p></p><a class="go" data-cc-pick></a><button type="button">Stay here</button></div>';
      bar.querySelector('p').textContent='It looks like you are in '+hit.name+'. Show store links for '+hit.name+'?';
      var go=bar.querySelector('a.go');go.textContent='Go to '+hit.name;go.href='/'+hit.cc+'/';go.setAttribute('data-cc',hit.cc);
      bar.querySelector('button').addEventListener('click',function(){set(DIS,'1');bar.remove()});
      h.parentNode.insertBefore(bar,h);
    });
  }
})();

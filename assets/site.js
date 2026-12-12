(function(){
  var h=document.getElementById('siteHeader'),pg=document.getElementById('progress');
  function onScroll(){
    var y=window.scrollY||0;
    h.classList.toggle('scrolled',y>12);
    var max=document.documentElement.scrollHeight-window.innerHeight;
    pg.style.transform='scaleX('+(max>0?Math.min(y/max,1):0)+')';
  }
  window.addEventListener('scroll',onScroll,{passive:true});onScroll();

  var mb=document.getElementById('menuBtn'),mn=document.getElementById('mobileNav');
  mb.addEventListener('click',function(){
    var open=mb.getAttribute('aria-expanded')==='true';
    mb.setAttribute('aria-expanded',String(!open));
    mn.classList.toggle('open',!open);
  });

  var sp=document.getElementById('searchPanel'),si=document.getElementById('searchInput'),sl=document.getElementById('searchList'),data=null;
  function load(cb){
    if(data){cb();return}
    fetch('/assets/search.json').then(function(r){return r.json()}).then(function(d){data=d;cb()}).catch(function(){data=[];cb()});
  }
  function render(){
    var q=si.value.trim().toLowerCase();
    var items=data||[];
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
  function openS(){sp.classList.add('open');load(render);setTimeout(function(){si.focus()},30)}
  function closeS(){sp.classList.remove('open')}
  document.getElementById('searchOpen').addEventListener('click',openS);
  si.addEventListener('input',render);
  sp.addEventListener('click',function(e){if(e.target===sp)closeS()});
  document.addEventListener('keydown',function(e){
    if(e.key==='Escape')closeS();
    var t=(e.target.tagName||'').toLowerCase();
    if(e.key==='/'&&t!=='input'&&t!=='textarea'){e.preventDefault();openS()}
  });
})();

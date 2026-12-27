/* "What is in QBace?" dropdown: hover, click, keyboard */
(function(){
  var wide=window.matchMedia('(min-width:901px)'), hover=window.matchMedia('(hover:hover)');
  document.querySelectorAll('.dd').forEach(function(d){
    var b=d.querySelector('.dd-btn'), byHover=false;
    function set(o){ d.classList.toggle('on',o); b.setAttribute('aria-expanded',o?'true':'false'); }
    if(/^\/(bootcamps|practice|university|prof-q)\//.test(location.pathname)) d.classList.add('here');
    b.addEventListener('click',function(){
      if(!wide.matches) return;
      if(byHover){ byHover=false; set(true); return; }
      set(!d.classList.contains('on'));
    });
    d.addEventListener('mouseenter',function(){ if(wide.matches&&hover.matches&&!d.classList.contains('on')){ byHover=true; set(true); } });
    d.addEventListener('mouseleave',function(){ if(wide.matches&&hover.matches){ byHover=false; set(false); } });
    d.addEventListener('focusout',function(e){ if(e.relatedTarget&&!d.contains(e.relatedTarget)) set(false); });
    d.querySelectorAll('a').forEach(function(a){ a.addEventListener('click',function(){ set(false); }); });
    document.addEventListener('click',function(e){ if(!d.contains(e.target)) set(false); });
    document.addEventListener('keydown',function(e){ if(e.key==='Escape'&&d.classList.contains('on')){ set(false); b.focus(); } });
  });
})();

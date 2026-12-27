(function(){
var f=document.getElementById('us'),i=document.getElementById('us-q'),out=document.getElementById('us-r'),st=document.getElementById('us-s'),br=document.getElementById('us-b');
if(!f)return;var D=null,V=null,wait=null;
function norm(s){return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/['\u2019]/g,'').replace(/ae/g,'e').replace(/oe/g,'e').replace(/[^a-z0-9]+/g,' ').trim()}
function esc(s){return s.replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function load(){if(!wait)wait=fetch('/university/search.json').then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){
 V={};D=j.map(function(d){d.T=' '+norm(d.t+' '+d.a);d.Q=' '+norm(d.q);d.H=' '+norm(d.h);d.B=' '+norm(d.b);(d.T+d.Q+d.H+d.B).split(' ').forEach(function(w){if(w.length>4)V[w]=1});return d})}).catch(function(e){wait=null;throw e});return wait}
function near(a,b){if(Math.abs(a.length-b.length)>1)return 0;var x=0,y=0,m=0;while(x<a.length&&y<b.length){if(a[x]===b[y]){x++;y++;continue}if(++m>1)return 0;if(a[x]===b[y+1]&&a[x+1]===b[y]){x+=2;y+=2}else if(a.length>b.length)x++;else if(a.length<b.length)y++;else{x++;y++}}return m+(a.length-x)+(b.length-y)<2}
var stop={of:1,the:1,and:1,'in':1,a:1,an:1,on:1,'for':1,to:1,is:1,what:1,how:1,with:1};
function find(ws){var r=[];D.forEach(function(d){var s=0;for(var k=0;k<ws.length;k++){var alts=ws[k],b=0;for(var n=0;n<alts.length;n++){var w=' '+alts[n];b=Math.max(b,d.T.indexOf(w)>-1?20:0,d.Q.indexOf(w)>-1?9:0,d.H.indexOf(w)>-1?5:0,d.B.indexOf(w)>-1?1:0)}if(!b)return;s+=b}
 r.push([s,d])});return r.sort(function(a,b){return b[0]-a[0]})}
function snip(d,ws){if(d.Q.indexOf(' '+ws[0][0])>-1||d.T.indexOf(' '+ws[0][0])>-1)return'';var S=d.b.split(/(?<=[.?]) |\n/);for(var k=0;k<S.length;k++){var n=' '+norm(S[k]);if(ws.some(function(a){return a.some(function(w){return n.indexOf(' '+w)>-1})}))return S[k].length>170?S[k].slice(0,170)+'...':S[k]}return''}
function show(){var q=i.value.trim(),n=norm(q),ws=n.split(' ').filter(function(w){return w&&!stop[w]});
 var u=location.pathname+(q?'?q='+encodeURIComponent(q):'');history.replaceState(null,'',u);
 if(!ws.length||n.length<2){out.innerHTML='';st.textContent='';br.hidden=false;return}
 load().then(function(){if(i.value.trim()!==q)return;var A=ws.map(function(w){return[w]}),r=find(A),fx='';
  if(!r.length){A=ws.map(function(w){if(w.length<5)return[w];var c=Object.keys(V).filter(function(v){return near(w,v)});return c.length?c:[w]});r=find(A);if(r.length)fx=' (closest spelling)'}
  br.hidden=true;st.textContent=r.length?r.length+(r.length===1?' answer':' answers')+' for "'+q+'"'+fx:'No answer yet for "'+q+'". Try one word, such as the name of the disease.';
  out.innerHTML=r.map(function(x){var d=x[1],s=snip(d,A);return'<li><a href="'+d.u+'"><span class="mk">'+d.m+' marks</span><b>'+esc(d.t)+'</b><span class="cs">'+esc(d.q.length>210?d.q.slice(0,210)+'...':d.q)+'</span>'+(s?'<span class="ol">In the answer: '+esc(s)+'</span>':'')+'<span class="ol">'+esc(d.p)+', question '+esc(d.n)+'</span></a></li>'}).join('')
 }).catch(function(){st.textContent='The search did not load. Check your connection and type again.'})}
var t;i.addEventListener('input',function(){clearTimeout(t);t=setTimeout(show,120)});i.addEventListener('focus',function(){load().catch(function(){})});
f.addEventListener('submit',function(e){e.preventDefault();show();i.blur()});
document.querySelectorAll('[data-us]').forEach(function(b){b.addEventListener('click',function(){i.value=b.getAttribute('data-us');show()})});
var q0=new URLSearchParams(location.search).get('q');if(q0){i.value=q0;show()}
})();

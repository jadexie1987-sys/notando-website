(function(){
  /* Mobile menu */
  var top=document.querySelector('.top'), mb=document.querySelector('.menu-btn');
  if(top&&mb){mb.addEventListener('click',function(){var o=top.classList.toggle('open');mb.setAttribute('aria-expanded',o?'true':'false')})}

  /* Dropdowns (language + products): one open at a time, close on outside click / Esc */
  var dds=[].slice.call(document.querySelectorAll('details.lang,details.navdd'));
  dds.forEach(function(d){d.addEventListener('toggle',function(){if(d.open)dds.forEach(function(o){if(o!==d)o.open=false})})});
  document.addEventListener('click',function(e){dds.forEach(function(d){if(d.open&&!d.contains(e.target))d.open=false})});
  document.addEventListener('keydown',function(e){if(e.key==='Escape')dds.forEach(function(d){if(d.open){d.open=false;d.querySelector('summary').focus()}})});

  /* Pen stroke: line thickness grows with pressure */
  var svg=document.getElementById('penstroke');
  if(svg){
    var W=560,H=64,N=90,top=[],bot=[];
    for(var i=0;i<=N;i++){
      var t=i/N, x=8+t*(W-16);
      var y=H/2+Math.sin(t*Math.PI*2.4)*14*(1-.25*t);
      var w=1.2+Math.pow(t,1.6)*15;
      top.push([x,y-w/2]); bot.push([x,y+w/2]);
    }
    var d='M'+top.map(function(p){return p[0].toFixed(1)+' '+p[1].toFixed(1)}).join('L')+
          'L'+bot.reverse().map(function(p){return p[0].toFixed(1)+' '+p[1].toFixed(1)}).join('L')+'Z';
    svg.innerHTML='<path d="'+d+'" fill="currentColor" stroke="currentColor" stroke-width=".6" stroke-linejoin="round"/>';
  }

  /* Galleries (product + cover) */
  [].slice.call(document.querySelectorAll('.gallery')).forEach(function(g){
    var box=g.querySelector('.g-main'), img=box.querySelector('img'), cap=g.querySelector('.g-cap');
    var thumbs=[].slice.call(g.querySelectorAll('.g-thumbs button'));
    thumbs.forEach(function(b){
      b.addEventListener('click',function(){
        thumbs.forEach(function(x){x.removeAttribute('aria-current')});
        b.setAttribute('aria-current','true');
        img.classList.add('is-swap');
        setTimeout(function(){
          img.src=b.dataset.src; img.alt=b.dataset.alt; cap.textContent=b.dataset.cap;
          box.classList.toggle('photo',!!b.dataset.photo);
          img.classList.remove('is-swap');
        },160);
      });
    });
  });

  /* Videos: click to load (MP4 file or YouTube/Vimeo link) */
  function embedUrl(u){
    var m=u.match(/(?:youtube\.com\/watch\?v=|youtu\.be\/)([\w-]{6,})/);
    if(m) return 'https://www.youtube-nocookie.com/embed/'+m[1]+'?autoplay=1&rel=0';
    m=u.match(/vimeo\.com\/(\d+)/);
    if(m) return 'https://player.vimeo.com/video/'+m[1]+'?autoplay=1&dnt=1';
    return null;
  }
  [].slice.call(document.querySelectorAll('.vbox[data-video]')).forEach(function(vb){
    var btn=vb.querySelector('.play'), msg=vb.querySelector('.msg');
    if(!btn) return;
    btn.addEventListener('click',function(){
      var src=vb.dataset.video, e=embedUrl(src), el;
      if(e){el=document.createElement('iframe');el.src=e;el.allow='autoplay; fullscreen; picture-in-picture';el.allowFullscreen=true;el.title=vb.dataset.title||'Video'}
      else{
        el=document.createElement('video');el.controls=true;el.autoplay=true;el.playsInline=true;el.preload='auto';el.src=src;
        if(vb.dataset.poster) el.poster=vb.dataset.poster;
        el.addEventListener('error',function(){el.remove();btn.hidden=false;if(msg) msg.hidden=false});
      }
      btn.hidden=true; vb.appendChild(el);
    });
  });

  /* Map: load Google Maps only after the visitor asks */
  var mapBtn=document.getElementById('mapbtn'), map=document.getElementById('map');
  if(mapBtn&&map){
    mapBtn.addEventListener('click',function(){
      var f=document.createElement('iframe');
      f.src=map.dataset.src; f.loading='lazy'; f.referrerPolicy='no-referrer-when-downgrade'; f.title=map.dataset.title||'Map';
      map.innerHTML=''; map.appendChild(f);
    });
  }
})();

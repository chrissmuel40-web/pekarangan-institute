(function(){
'use strict';
var $=function(s,r){return(r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
var rp=function(n){return 'Rp '+String(Math.round(Number(n)||0)).replace(/\B(?=(\d{3})+(?!\d))/g,'.')};

// Tahun footer
var yr=$('#yr');if(yr)yr.textContent=new Date().getFullYear();

// Menu mobile
var bg=$('.burger'),nav=$('#nav');if(bg&&nav)bg.addEventListener('click',function(){var o=nav.classList.toggle('open');bg.setAttribute('aria-expanded',o)});

// Filter katalog (cari, kategori, urut harga)
var list=$('#list');if(list){var cards=$$('.card',list);
 var runCat=function(){var q=($('#q').value||'').toLowerCase(),k=($('input[name=kat]:checked')||{}).value||'',s=$('#sort').value,n=0;
  cards.forEach(function(c){var ok=c.dataset.nama.indexOf(q)>-1&&(!k||c.dataset.kat===k);c.hidden=!ok;if(ok)n++});
  if(s)cards.slice().sort(function(a,b){return s==='asc'?a.dataset.harga-b.dataset.harga:b.dataset.harga-a.dataset.harga}).forEach(function(c){list.appendChild(c)});
  $('#count').textContent=n+' produk ditampilkan';$('#empty').hidden=n>0};
 ['#q','#sort'].forEach(function(s){$(s).addEventListener('input',runCat)});$$('input[name=kat]').forEach(function(r){r.addEventListener('change',runCat)});runCat()}

// Filter program
var f=$('#fokus');if(f)f.addEventListener('change',function(){$$('#plist .pg').forEach(function(c){c.hidden=!!f.value&&c.dataset.fokus!==f.value})});

// Galeri produk: klik thumbnail untuk mengganti foto utama
var gm=$('.detail .ph img');$$('.thumb').forEach(function(b){b.addEventListener('click',function(){if(!gm)return;gm.src=b.dataset.full;gm.alt=b.dataset.alt||gm.alt;$$('.thumb').forEach(function(x){x.classList.toggle('on',x===b)})})});

// ---------- Pengganti proses server: formulir pesanan & donasi ----------
// Situs statis tidak punya database. Formulir divalidasi di browser (aturan sama dengan versi PHP),
// lalu pesan siap kirim dibuka lewat email (atau WhatsApp bila nomor diisi di data/site.json).
var two=function(n){return('0'+n).slice(-2)};
var kode=function(pre){var d=new Date(),h='';
 try{var b=new Uint8Array(3);window.crypto.getRandomValues(b);for(var i=0;i<3;i++)h+=two(b[i].toString(16))}catch(x){h=('000000'+Math.floor(Math.random()*16777216).toString(16)).slice(-6)}
 return pre+'-'+String(d.getFullYear()).slice(2)+two(d.getMonth()+1)+two(d.getDate())+'-'+h.toUpperCase()};
var showErr=function(form,err){var g=$('.err.gen',form);if(g)g.textContent=err._||'';
 $$('label .err',form).forEach(function(s){var i=s.parentNode.querySelector('[name]');s.textContent=(i&&err[i.name])||''});return Object.keys(err).length===0};
var deliver=function(panel,form,subject,text){
 var wa=(form.dataset.wa||'').replace(/\D/g,''),mail='mailto:'+(form.dataset.email||'')+'?subject='+encodeURIComponent(subject)+'&body='+encodeURIComponent(text.replace(/\n/g,'\r\n'));
 var a=$('.ok-mail',panel);$('.ok-text',panel).value=text;
 if(wa){a.href='https://wa.me/'+wa+'?text='+encodeURIComponent(subject+'\n\n'+text);a.target='_blank';a.rel='noopener';a.textContent='Kirim lewat WhatsApp'}else a.href=mail;
 form.hidden=true;panel.hidden=false;try{panel.scrollIntoView({block:'start'})}catch(x){}
 if(wa)window.open(a.href,'_blank','noopener');else window.location.href=mail};
$$('.ok-copy').forEach(function(btn){btn.addEventListener('click',function(){var ta=$('.ok-text',btn.closest('.alert')),done=function(){btn.textContent='Tersalin ✓'};
 var fb=function(){ta.focus();ta.select();try{if(document.execCommand('copy'))done()}catch(x){}};
 if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(ta.value).then(done,fb);else fb()})});

// Formulir pesanan (halaman produk)
var of=$('.dform1');if(of)of.addEventListener('submit',function(ev){ev.preventDefault();
 var el=of.elements,nama=el.nama.value.trim(),kon=el.kontak.value.trim(),j=el.jumlah.value.trim(),jml=/^\d+$/.test(j)?parseInt(j,10):0,err={};
 if(nama===''||nama.length>100)err.nama='Isi nama (maksimal 100 karakter).';
 if(!/^[0-9+@.\-_a-zA-Z ]{5,60}$/.test(kon))err.kontak='Isi nomor telepon atau email yang valid.';
 if(jml<1||jml>50)err.jumlah='Jumlah antara 1 dan 50.';
 if(!showErr(of,err))return;
 var k=kode('PK'),total=jml*(+of.dataset.harga||0),panel=$('#ord-ok');
 $('.ok-kode',panel).textContent=k;
 deliver(panel,of,'Pesanan '+k+' - '+of.dataset.produk,['Halo Pekarangan,','','Saya ingin memesan:','Kode pesanan: '+k,'Produk: '+of.dataset.produk,'Jumlah: '+jml,'Total: '+rp(total),'Nama: '+nama,'Kontak: '+kon,'','Terima kasih.'].join('\n'))});

// Formulir donasi + ringkasan
var nom=$('#nominal');if(nom){var prog=$('#prog'),df=$('#dform');
 var pre=null;try{pre=new URLSearchParams(window.location.search).get('program')}catch(x){}
 if(pre)$$('option',prog).forEach(function(o){if(o.value===pre)prog.value=pre});
 var sum=function(){var v=parseInt((nom.value||'').replace(/\D/g,''),10)||0;$('#s-nom').textContent=rp(v);$('#s-tot').textContent=rp(v);$('#s-prog').textContent=prog.options[prog.selectedIndex].text;$$('.amt').forEach(function(a){a.classList.toggle('on',+a.dataset.v===v)})};
 $$('.amt').forEach(function(a){a.addEventListener('click',function(){nom.value=a.dataset.v;sum()})});nom.addEventListener('input',sum);prog.addEventListener('change',sum);sum();
 df.addEventListener('submit',function(ev){ev.preventDefault();
  var el=df.elements,min=+df.dataset.min||1000,v=parseInt((el.nominal.value||'').replace(/\D/g,''),10)||0,anon=el.anon.checked,nama=el.nama.value.trim(),mail=el.email.value.trim(),pesan=el.pesan.value.trim(),err={};
  var freq=$('input[name=freq]:checked',df).value,met=$('input[name=metode]:checked',df).value;
  if(!prog.value)err.program='Pilih program yang tersedia.';
  if(v<min||v>1000000000)err.nominal='Nominal minimal '+rp(min)+'.';
  if(!anon&&(nama===''||nama.length>100))err.nama='Isi nama (maksimal 100 karakter), atau pilih donasi anonim.';
  if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(mail)||mail.length>120)err.email='Format email belum benar.';
  if(pesan.length>500)err.pesan='Pesan maksimal 500 karakter.';
  if(!showErr(df,err))return;
  var k=kode('DN'),pn=prog.options[prog.selectedIndex].text,panel=$('#don-ok');
  $('.ok-nom',panel).textContent=rp(v);$('.ok-prog',panel).textContent=pn;$('.ok-kode',panel).textContent=k;
  deliver(panel,df,'Donasi '+k+' - '+pn,['Halo Pekarangan,','','Saya ingin berdonasi:','Kode donasi: '+k,'Program: '+pn,'Nominal: '+rp(v),'Frekuensi: '+freq,'Metode: '+met,'Nama: '+(anon?'Anonim':nama),'Email: '+mail,'Pesan: '+(pesan||'-'),'','Terima kasih.'].join('\n'))})}

// Transparansi: filter tanggal di browser (dulu GET ?dari=&sampai= diproses server) + unduh CSV
var tf=$('#tf');if(tf){var rows=$$('tr[data-d]'),isD=function(s){return /^\d{4}-\d{2}-\d{2}$/.test(s||'')};
 var put=function(id,v){var n=$('#'+id);if(n)n.textContent=v};
 var apply=function(){var a=tf.elements.dari.value,b=tf.elements.sampai.value,S={masuk:0,salur:0,proses:0,sel:0,pro:0,n:0},shown={};
  rows.forEach(function(r){var d=r.dataset.d,ok=(!isD(a)||d>=a)&&(!isD(b)||d<=b),tb=r.closest('table').id,v=+r.dataset.v,s=r.dataset.s;r.hidden=!ok;if(!ok)return;shown[tb]=(shown[tb]||0)+1;
   if(tb==='t-don'){if(s==='Diproses'||s==='Tersalurkan')S.masuk+=v;if(s==='Tersalurkan')S.salur+=v;if(s==='Diproses')S.proses+=v}
   else{if(s==='Selesai')S.sel+=v;if(s==='Diproses')S.pro+=v;if(s!=='Dibatalkan')S.n++}});
  $$('tr.empty-row').forEach(function(r){r.hidden=(shown[r.closest('table').id]||0)>0});
  put('s-masuk',rp(S.masuk));put('s-salur',rp(S.salur));put('s-proses',rp(S.proses));put('c-selesai',rp(S.sel));put('c-proses',rp(S.pro));put('c-n',S.n)};
 try{var qs=new URLSearchParams(window.location.search);if(isD(qs.get('dari')))tf.elements.dari.value=qs.get('dari');if(isD(qs.get('sampai')))tf.elements.sampai.value=qs.get('sampai')}catch(x){}
 tf.addEventListener('submit',function(ev){ev.preventDefault();apply();
  try{var p=[];if(tf.elements.dari.value)p.push('dari='+tf.elements.dari.value);if(tf.elements.sampai.value)p.push('sampai='+tf.elements.sampai.value);window.history.replaceState(null,'',p.length?'?'+p.join('&'):window.location.pathname)}catch(x){}});
 apply()}

// Unduh CSV tabel (hanya baris yang sedang tampil)
$$('[data-csv]').forEach(function(b){b.addEventListener('click',function(){var rows=$$('#'+b.dataset.csv+' tr').filter(function(r){return !r.hidden}).map(function(r){return $$('th,td',r).map(function(c){return '"'+c.textContent.replace(/"/g,'""')+'"'}).join(',')}).join('\n');
 var a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff'+rows],{type:'text/csv;charset=utf-8'}));a.download='laporan-donasi.csv';document.body.appendChild(a);a.click();document.body.removeChild(a)})});
})();

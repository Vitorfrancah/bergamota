import re,base64,sys
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"
s=open(ROOT+'qa/index.html').read()
out=ROOT
# favicon -> arquivo
m=re.search(r'<link rel="icon" type="image/png" href="data:image/png;base64,([^"]+)">',s)
open(out+'icon.png','wb').write(base64.b64decode(m.group(1)))
head_add='''<link rel="manifest" href="/manifest.json">
<link rel="apple-touch-icon" href="/icon-512.png">
<meta name="theme-color" content="#1d4536">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Bergamota">
<script src="/vendor/firebase-app-compat.js"></script>
<script src="/vendor/firebase-auth-compat.js"></script>
<script src="/vendor/firebase-firestore-compat.js"></script>
<script src="/config.js?v=BUILDV"></script>
'''
s=s.replace(m.group(0),'<link rel="icon" type="image/png" href="/icon.png">\n'+head_add,1)
s=re.sub(r'<meta name="claude:[^>]*>\n?','',s)
R=[
("""  try{db=await claude.use('db');user=await claude.use('user')}catch(_){db=null}
  if(!db){clearTimeout(timer);gate('Área restrita','Este caderno é só do casal. Entre com a conta Claude que foi convidada para ver os dados.','preoc');return}
  try{myId=user?await user.id():null}catch(_){myId=null}""",
"""  clearTimeout(timer);
  const u=await fbLogin();if(!u)return;
  const timer2=setTimeout(()=>gate('Bergamota não achou o caderno','Verifique a internet e recarregue a página.','preoc'),15000);
  if(u.demo){db=demoDb();user={id:async()=>'demo',me:async()=>({name:'Ana'})};myId='demo';demoBar()}
  else{db=firebase.firestore();user={id:async()=>u.uid,me:async()=>({name:u.displayName||''})};myId=u.uid}"""),
("const err=()=>{clearTimeout(timer);gate('Acesso negado','Sua conta não tem permissão para este caderno. Peça para o dono compartilhar com você com acesso de edição.','preoc')};",
 "let errShown=false;const err=e=>{clearTimeout(timer2);console.error('[firestore]',e&&e.code,e&&e.message);if(u.demo||errShown)return;errShown=true;lgScreen({blocked:{email:u.email,code:e&&e.code||''}})};"),
("const first=!ready.c;ready.c=true;clearTimeout(timer);","const first=!ready.c;ready.c=true;clearTimeout(timer2);"),
("""<p style="margin:0">O acesso é pelo login da conta Claude. Só quem o dono da página convidar com permissão de edição consegue abrir e ver os dados; quem entra vê tudo. Para convidar, use o botão Compartilhar da página no claude.ai.</p></section>""",
 """<p style="margin:0">Só entram as contas Google liberadas para o casal. Quem entra vê tudo.</p><p class="note" style="margin:10px 0 0">${fbUser?`Você está como <b>${esc(fbUser.email||'')}</b>. <button type="button" class="btn link" id="fbsair">Sair desta conta</button>`:'Você está na demonstração, com dados fictícios.'}</p></section>"""),
]
for a,b in R:
  assert s.count(a)==1,a[:60]; s=s.replace(a,b)
# bind do botão sair: delegação global
login_js='''
'''+open(ROOT+'tools/demo.js').read()+'''
let fbUser=null;
const fbOut=()=>{const b=document.createElement('p');b.className='note';b.innerHTML='<button type="button" class="btn link">Entrar com outra conta</button>';b.querySelector('button').onclick=()=>firebase.auth().signOut().then(()=>location.reload());const g=document.querySelector('.gate');g&&g.appendChild(b)};
document.addEventListener('click',e=>{if(e.target.closest('#fbsair'))firebase.auth().signOut().then(()=>location.reload())});
const DEMO_ON=()=>{try{return new URLSearchParams(location.search).has('demo')||sessionStorage.getItem('bg-demo')==='1'}catch(_){return false}};
const demoGo=()=>{try{sessionStorage.setItem('bg-demo','1')}catch(_){}location.reload()};
const demoExit=()=>{try{sessionStorage.removeItem('bg-demo')}catch(_){}location.href=location.pathname};
function demoBar(){const d=document.createElement('div');d.className='demobar';d.innerHTML='<span><b>Demonstração</b> com dados fictícios. O que você mudar fica só neste navegador.</span><span><button type="button" data-d="r">Recomeçar</button><button type="button" data-d="x">Sair</button></span>';
  d.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.d==='r'){demoDb().reset();location.reload()}else demoExit()});document.body.prepend(d)}
const withT=(p,ms,v)=>Promise.race([p,new Promise(r=>setTimeout(()=>r(v),ms))]);
let lgBlink=null,lgDone=null;
const AUTHMSG={
 'auth/popup-blocked':'O navegador bloqueou a janela do Google. Clique no ícone de janela bloqueada na barra de endereço, escolha permitir e tente de novo.',
 'auth/popup-closed-by-user':'A janela do Google foi fechada antes de terminar. Tente de novo.',
 'auth/cancelled-popup-request':'A janela do Google foi fechada antes de terminar. Tente de novo.',
 'auth/unauthorized-domain':'Este endereço ('+location.host+') não está liberado no Firebase. Inclua em Authentication, Configurações, Domínios autorizados.',
 'auth/operation-not-allowed':'O login com Google está desativado no Firebase (Authentication, Método de login).',
 'auth/network-request-failed':'Sem conexão com o Google. Verifique a internet e tente de novo.',
 'auth/operation-not-supported-in-this-environment':'Este modo do navegador não abre a janela do Google. Abra o site direto no Chrome ou no Safari.',
 'auth/web-storage-unsupported':'O navegador está bloqueando o armazenamento deste site. Libere os cookies de '+location.host+' e tente de novo.',
 'auth/internal-error':'O Google não respondeu. Recarregue a página e tente de novo.'};
const authMsg=e=>{const c=e&&e.code||'';console.error('[login]',c,e&&e.message);return(AUTHMSG[c]||'Não deu para entrar.')+(c?' ('+c+')':'')};
const okEmail=x=>!!x&&!!x.emailVerified&&(window.BERGAMOTA_EMAILS||[]).map(e=>e.toLowerCase()).includes((x.email||'').toLowerCase());
const AUTH_PROXY=!!window.BERGAMOTA_AUTH_PROXY&&/[.]vercel[.]app$/.test(location.hostname);
function lgScreen(o={}){
  const bad=!!(o.deny||o.blocked);
  const st={mood:bad?'preoc':'ok',ex:0,ey:0,tail:0,paw:0,sweat:bad};
  const cat=m=>pxsvg(buildHead({...st,mood:m}).slice(0,37));
  const h1=o.blocked?'O banco não liberou o acesso':o.deny?'Essa conta não tem acesso':'Entre no caderno de vocês';
  const tx=o.blocked?'Você entrou como <b>'+esc(o.blocked.email||'')+'</b>, mas o banco de dados recusou a leitura'+(o.blocked.code?' ('+esc(o.blocked.code)+')':'')+'. Confira se esse email está nas regras do Firestore.'
    :o.deny?'A conta <b>'+esc(o.deny)+'</b> não está liberada. Entre com a conta Google de vocês.':'As contas, o cartão e o cofre do casal, num lugar só.';
  app.innerHTML=`<div class="lgx"><div class="lgsky"><div class="phills">${pxHillsC()}</div>
    <div class="lgbrand"><img src="/icon.png" alt="" width="34" height="34"><b>Bergamota</b></div>
    <p class="lgkick">Finanças do casal</p></div>
   <div class="lgwrap"><div class="lgcat" aria-hidden="true"><span class="lgh">${cat(st.mood)}</span><span class="lgp">${pxsvg(buildPaws(st))}</span></div>
   <div class="lgcard">
    <h1>${h1}</h1>
    <p>${tx}</p>
    <button type="button" class="lgg" id="lgg"><svg viewBox="0 0 48 48" width="20" height="20" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.4-.4-3.5z"/><path fill="#FF3D00" d="m6.3 14.7 6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-7.9l-6.5 5C9.5 39.6 16.2 44 24 44z"/><path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z"/></svg><span>${bad?'Entrar com outra conta':'Entrar com Google'}</span></button>
    ${o.blocked?'<p class="lgsm"><button type="button" class="btn link" id="lgre">Tentar de novo</button></p>':''}
    <p class="lgerr" id="lgerr" role="alert" ${o.err?'':'hidden'}>${esc(o.err||'')}</p>
    <div class="lgor"><span>ou</span></div>
    <button type="button" class="lgd" id="lgd">Ver demonstração</button>
    <small class="lgsm">Dados fictícios, sem precisar de conta.</small>
   </div></div></div>`;
  clearInterval(lgBlink);lgBlink=setInterval(()=>{const h=document.querySelector('.lgh');if(!h){clearInterval(lgBlink);return}if(reduce)return;h.innerHTML=cat('piscar');setTimeout(()=>{const h2=document.querySelector('.lgh');if(h2)h2.innerHTML=cat(st.mood)},160)},3600);
  document.getElementById('lgd').onclick=demoGo;
  const re=document.getElementById('lgre');if(re)re.onclick=()=>location.reload();
  const msg=(t,info)=>{const e=document.getElementById('lgerr');if(!e)return;e.hidden=false;e.classList.toggle('info',!!info);e.textContent=t};
  // signInWithPopup precisa ser chamado direto no clique, sem nenhum await antes, senão o Chrome bloqueia a janela.
  document.getElementById('lgg').onclick=()=>{const btn=document.getElementById('lgg');btn.disabled=true;msg('Abrindo a janela do Google…',true);
    const p=new firebase.auth.GoogleAuthProvider();p.setCustomParameters({prompt:'select_account'});
    const tw=setTimeout(()=>msg('Esperando a janela do Google. Se ela não apareceu, confira se o navegador bloqueou a janela (ícone na barra de endereço).',true),8000);
    firebase.auth().signInWithPopup(p).then(r=>{clearTimeout(tw);const x=r&&r.user,em=x&&x.email||'';
      if(!okEmail(x)){btn.disabled=false;console.warn('[login] email não liberado:',em);lgScreen({deny:em});return}
      msg('Entrou como '+em+'. Abrindo o caderno…',true);fbUser=x;
      if(lgDone)lgDone(x);else location.reload()})
    .catch(e=>{clearTimeout(tw);btn.disabled=false;
      if(e&&/operation-not-supported-in-this-environment|popup-blocked/.test(e.code||'')&&AUTH_PROXY){try{sessionStorage.setItem('bg-redir','1')}catch(_){}firebase.auth().signInWithRedirect(p).catch(e2=>msg(authMsg(e2)));return}
      msg(authMsg(e),/popup-closed|cancelled-popup/.test(e&&e.code||''))})}}
async function fbLogin(){
  if(DEMO_ON()){try{sessionStorage.setItem('bg-demo','1')}catch(_){}return{demo:true}}
  try{
    if(!window.firebase||!window.BERGAMOTA_FIREBASE)throw new Error('arquivos do login não carregaram');
    const conf={...window.BERGAMOTA_FIREBASE};if(AUTH_PROXY)conf.authDomain=location.host;
    if(!firebase.apps.length)firebase.initializeApp(conf);
    const auth=firebase.auth();auth.languageCode='pt';
    await auth.setPersistence(firebase.auth.Auth.Persistence.LOCAL).catch(e=>console.error('[login] persistência',e.code,e.message));
    let fromRedir=false;try{fromRedir=sessionStorage.getItem('bg-redir')==='1';sessionStorage.removeItem('bg-redir')}catch(_){}
    let redirErr=null;await withT(auth.getRedirectResult().catch(e=>{redirErr=e}),5000);
    const u=await withT(new Promise(r=>{const off=auth.onAuthStateChanged(x=>{off();r(x)})}),8000,null);
    if(okEmail(u)){fbUser=u;return u}
    const o=u?{deny:u.email}:{};
    if(u&&!u.emailVerified)o.err='O email '+u.email+' não está verificado no Google.';
    else if(u)console.warn('[login] email não liberado:',u.email);
    else if(redirErr)o.err=authMsg(redirErr);
    else if(fromRedir)o.err='Você voltou do Google, mas o navegador não entregou o login ao site. Tente de novo pelo botão abaixo.';
    lgScreen(o);
    const u2=await new Promise(r=>{lgDone=r});lgDone=null;return u2
  }catch(e){console.error('[login]',e);lgScreen({err:'O login não carregou: '+(e.message||e)+'. Recarregue a página.'});return null}}
'''
a="(async()=>{\n  const timer=setTimeout("
assert s.count(a)==1
s=s.replace(a,login_js+a)
css='.gate .gbtn{display:inline-flex;align-items:center;gap:10px;margin-top:14px;background:#fff;color:#1f2a24;border:1px solid var(--line);font-weight:700}.gate .gbtn svg{flex:none}.gate .gdemo{margin-top:22px}.gate .gdemo small{color:var(--mut)}.demobar{display:flex;flex-wrap:wrap;gap:6px 16px;justify-content:center;align-items:center;padding:8px 14px;background:#f6bd3c;color:#2a1a12;font-size:13px}.demobar button{font:inherit;font-weight:700;background:none;border:0;color:inherit;text-decoration:underline;cursor:pointer;padding:2px 6px}\n'
css+='.lgx{position:fixed;inset:0;overflow-y:auto;z-index:50;display:flex;flex-direction:column;align-items:stretch;background:var(--bg)}\n.lgsky{position:relative;background:#1d4536;color:#fff;min-height:44vh;padding:28px 6vw 0;display:flex;flex-direction:column}\n.lgsky .phills .phill{height:180px}\n.lgbrand{position:relative;z-index:1;display:flex;align-items:center;gap:10px;font-size:22px}.lgbrand img{image-rendering:auto}\n.lgkick{position:relative;z-index:1;margin:6px 0 0 44px;color:#cfe3d8;font-size:14px;font-weight:600}\n.lgwrap{position:relative;width:min(420px,calc(100% - 40px));margin:-40px auto 40px;z-index:2}\n.lgcat{position:absolute;z-index:4;left:50%;transform:translateX(-50%);bottom:100%;width:168px;height:111px;margin-bottom:-14px;pointer-events:none}\n.lgcat .lgh,.lgcat .lgh svg{display:block;width:168px;height:111px}\n.lgcat .lgp{position:absolute;left:0;bottom:-12px;width:168px;height:24px;z-index:3}.lgcat .lgp svg{display:block;width:100%;height:100%}\n.lgcard{position:relative;background:var(--card,#fff);border:4px solid #2a1a12;padding:34px 26px 24px;text-align:center;box-shadow:8px 8px 0 rgba(42,26,18,.16)}\n.lgcard h1{font-size:24px;line-height:1.15;margin:0 0 8px;letter-spacing:-.01em}\n.lgcard>p{margin:0 0 22px;color:var(--mut)}\n.lgg{display:flex;align-items:center;justify-content:center;gap:12px;width:100%;padding:14px 16px;font:inherit;font-weight:800;font-size:16px;background:#1d4536;color:#fff;border:0;cursor:pointer;box-shadow:0 4px 0 #0f2a20;transition:transform .08s,box-shadow .08s}\n.lgg svg{background:#fff;border-radius:3px;padding:3px;width:26px;height:26px}\n.lgg:hover{filter:brightness(1.08)}.lgg:active{transform:translateY(3px);box-shadow:0 1px 0 #0f2a20}.lgg:disabled{opacity:.7;cursor:wait}\n.lgg:focus-visible,.lgd:focus-visible{outline:3px solid var(--tang);outline-offset:3px}\n.lgerr{margin:12px 0 0;color:#c0392b;font-size:14px}.lgerr.info{color:var(--mut)}\n.lgor{display:flex;align-items:center;gap:12px;margin:22px 0 16px;color:var(--mut);font-size:13px}.lgor:before,.lgor:after{content:"";flex:1;border-top:2px dashed var(--line)}\n.lgd{width:100%;padding:12px 16px;font:inherit;font-weight:800;color:var(--tang-d);background:transparent;border:2px solid currentColor;cursor:pointer}\n.lgd:hover{background:light-dark(#fdebdc,#3a2614)}\n.lgsm{display:block;margin-top:8px;color:var(--mut);font-size:13px}\n@media(max-width:600px){.lgsky{min-height:38vh;padding-top:22px}.lgcard{padding:30px 20px 22px}.lgcard h1{font-size:21px}}\n'
s=s.replace('</style>',css+'</style>',1)
import time
s=s.replace('BUILDV',str(int(time.time())))
open(out+'index.html','w').write(s)
print('ok',len(s))

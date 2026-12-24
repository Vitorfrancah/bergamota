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
<script src="/config.js"></script>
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
 "const err=e=>{clearTimeout(timer2);console.error(e);gate('Acesso negado','A conta '+esc(u.email)+' não tem permissão para este caderno.','preoc');fbOut()};"),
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
async function fbLogin(){
  if(DEMO_ON()){try{sessionStorage.setItem('bg-demo','1')}catch(_){}return{demo:true}}
  firebase.initializeApp(window.BERGAMOTA_FIREBASE);
  const auth=firebase.auth();auth.languageCode='pt';
  try{await auth.getRedirectResult()}catch(e){console.error(e)}
  const u=await new Promise(r=>{const off=auth.onAuthStateChanged(x=>{off();r(x)})});
  const ok=x=>x&&x.emailVerified&&(window.BERGAMOTA_EMAILS||[]).map(e=>e.toLowerCase()).includes((x.email||'').toLowerCase());
  if(u&&ok(u)){fbUser=u;return u}
  if(u){gate('Acesso negado','A conta '+esc(u.email)+' não faz parte deste caderno. Entre com a conta Google de vocês.','preoc');fbOut();return null}
  gate('Bergamota finanças','O caderno de contas de vocês dois. Entre com a sua conta Google.','ok');
  const b=document.createElement('div');b.innerHTML='<button type="button" class="btn o gbtn"><svg viewBox="0 0 48 48" width="20" height="20" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.4-.4-3.5z"/><path fill="#FF3D00" d="m6.3 14.7 6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-7.9l-6.5 5C9.5 39.6 16.2 44 24 44z"/><path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z"/></svg>Entrar com Google</button><p class="note gerr" hidden></p><p class="gdemo"><button type="button" class="btn link" id="gdemo">Ver demonstração</button><br><small>Abre o app com dados fictícios, sem precisar de conta.</small></p>';
  document.querySelector('.gate').appendChild(b);b.querySelector('#gdemo').onclick=demoGo;
  b.querySelector('button').onclick=async()=>{const p=new firebase.auth.GoogleAuthProvider();p.setCustomParameters({prompt:'select_account'});
    try{await auth.signInWithPopup(p);location.reload()}catch(e){if(/popup-blocked|operation-not-supported/.test(e.code||''))auth.signInWithRedirect(p);else if(!/popup-closed|cancelled-popup/.test(e.code||'')){const t=b.querySelector('.gerr');t.hidden=false;t.textContent='Não deu para entrar: '+(e.message||e.code)}}};
  return null}
'''
a="(async()=>{\n  const timer=setTimeout("
assert s.count(a)==1
s=s.replace(a,login_js+a)
css='.gate .gbtn{display:inline-flex;align-items:center;gap:10px;margin-top:14px;background:#fff;color:#1f2a24;border:1px solid var(--line);font-weight:700}.gate .gbtn svg{flex:none}.gate .gdemo{margin-top:22px}.gate .gdemo small{color:var(--mut)}.demobar{display:flex;flex-wrap:wrap;gap:6px 16px;justify-content:center;align-items:center;padding:8px 14px;background:#f6bd3c;color:#2a1a12;font-size:13px}.demobar button{font:inherit;font-weight:700;background:none;border:0;color:inherit;text-decoration:underline;cursor:pointer;padding:2px 6px}\n'
s=s.replace('</style>',css+'</style>',1)
open(out+'index.html','w').write(s)
print('ok',len(s))

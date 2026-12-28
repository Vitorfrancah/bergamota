function demoDb(){
  const KEY='bergamota-demo-v1';
  let store=null;try{store=JSON.parse(localStorage.getItem(KEY)||'null')}catch(_){}
  if(!store){store={};
    const y=new Date().getFullYear(),cur=y+'-'+String(new Date().getMonth()+1).padStart(2,'0');
    const K=m=>y+'-'+String(m).padStart(2,'0');
    store['config/main']={a:'Ana',b:'Léo',start:y,base:[{id:'b1',name:'Poupança',amt:8000,who:'ab'},{id:'b2',name:'Tesouro Selic',amt:3500,who:'a'}],meta:{name:'Viagem para o Japão',amt:40000,mensal:1800},users:{demo:'a'},cofres:[
      {id:'v1',name:'Minha reserva',who:'a',meta:15000,mv:[{id:'m1',d:K(1)+'-05',t:'ini',v:6200,nt:''},{id:'m2',d:K(1)+'-20',t:'in',v:800,nt:''},{id:'m3',d:K(1)+'-28',t:'out',v:-350,nt:'Dentista'}]},
      {id:'v2',name:'Aposentadoria',who:'b',meta:0,mv:[{id:'m1',d:K(1)+'-10',t:'ini',v:18400,nt:''},{id:'m2',d:K(1)+'-30',t:'adj',v:212.4,nt:'Rendimento'}]}]};
    const bills={};for(let m=1;m<=12;m++)bills[K(m)]=[1620,1480,1750,1530,1690,1820,1580,1710,1640,1900,1770,1850][m-1];
    const F=[
      {id:'f1',name:'Aluguel',amt:2800,who:'ab',cat:'Moradia'},
      {id:'f2',name:'Condomínio',amt:640,who:'ab',cat:'Moradia'},
      {id:'f3',name:'Luz',amt:235,who:'ab',cat:'Contas'},
      {id:'f4',name:'Internet',amt:120,who:'a',cat:'Contas'},
      {id:'f5',name:'Streaming',amt:55.9,who:'a',cat:'Assinaturas'},
      {id:'f6',name:'Academia',amt:119,who:'b',cat:'Saúde'},
      {id:'f7',name:'Plano de saúde',amt:690,who:'ab',cat:'Saúde',ra:.6},
      {id:'f8',name:'Financiamento do carro',amt:1380,who:'b',cat:'Financiamento',inst:{n:48,at:18,ref:K(1)}},
      {id:'f9',name:'Notebook',amt:420,who:'a',cat:'Educação',inst:{n:10,at:1,ref:K(5)}},
      {id:'f10',name:'Cartão roxinho',amt:0,who:'ab',kind:'card',cat:'Cartão de crédito',bills,
        items:[{name:'Mercado do mês',amt:780,cat:'Mercado'},{name:'Aplicativo de corrida',amt:160,cat:'Transporte'},{name:'Ração do Pipoca',amt:140,cat:'Pets'},{name:'Tênis',amt:210,cat:'Outros',inst:{n:3,at:1,ref:K(10)}}]}
    ].map((f,i)=>({on:true,order:i+1,inst:null,...f}));
    F.forEach(f=>store['fixed/'+f.id]=f);
    const EX=[['Feira do sábado','Mercado',186,'ab'],['Farmácia','Saúde',74.5,'a'],['Pizza de sexta','Restaurantes',98,'ab'],['Cinema','Lazer',64,'b'],['Presente da mãe','Presentes',220,'a'],['Veterinário','Pets',180,'ab'],['Padaria','Mercado',42,'b'],['Gasolina','Transporte',250,'b'],['Jantar fora','Restaurantes',165,'ab'],['Show','Lazer',300,'a']];
    const sv=[[900,700],[800,600],[1000,800],[700,500],[1100,900],[900,900],[1200,700],[800,800],[1000,600],[900,1000],[1200,900],[600,400]];
    for(let m=1;m<=12;m++){const k=K(m);if(k>cur)break;
      const ex=[0,1,2].map(j=>{const e=EX[(m*3+j)%EX.length];return{id:'e'+m+j,desc:e[0],cat:e[1],amt:e[2],who:e[3]}});
      const PD={f1:{a:true,b:true},f2:{a:true,b:false},f4:true,f5:true,f6:true,f8:true};let fx=F.filter(f=>activeIn(f,k)).map(f=>({...snap(f,k),paid:k<cur?(f.who==='ab'?{a:true,b:true}:true):(PD[f.id]||(f.who==='ab'?{a:false,b:false}:false))}));
      store['months/'+k]={key:k,inc:{a:6500,b:5800},card:{a:0,b:0},save:{a:sv[m-1][0],b:sv[m-1][1]},fixed:fx,extras:ex,note:k===cur?'Lembrar de renovar o seguro do carro.':'',upd:Date.now()}}
  }
  const ls=new Set(),save=()=>{try{localStorage.setItem(KEY,JSON.stringify(store))}catch(_){}};
  const snapOf=k=>({id:k.split('/').pop(),exists:k in store,data:()=>structuredClone(store[k]),metadata:{fromCache:false}});
  const fire=()=>setTimeout(()=>ls.forEach(f=>f()),0);
  return{
    reset(){localStorage.removeItem(KEY)},
    doc:k=>({onSnapshot(cb){const f=()=>cb(snapOf(k));ls.add(f);setTimeout(f,30);return()=>ls.delete(f)},
      async set(v){store[k]=structuredClone(v);save();fire()},async delete(){delete store[k];save();fire()}}),
    collection:c=>({onSnapshot(cb){const f=()=>cb({docs:Object.keys(store).filter(k=>k.startsWith(c+'/')).map(snapOf),metadata:{fromCache:false}});ls.add(f);setTimeout(f,30);return()=>ls.delete(f)}})
  }}

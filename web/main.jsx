import React,{useState,useEffect} from 'react'
import {createRoot} from 'react-dom/client'
const sections='patients doctors appointments pharmacy billing laboratory records notifications'.split(' ')
function Desk(){
 const [key,login]=useState(''), [page,go]=useState('patients'), [rows,show]=useState([]), [msg,say]=useState(''), [tick,reload]=useState(0)
 async function call(domain,entry,token=key){
  const res=await fetch('/api/'+domain,{headers:{'X-Staff-Key':token,'Content-Type':'application/json'},method:entry?'POST':'GET',body:entry ? JSON.stringify(entry) : undefined})
  if(!res.ok) throw Error(res.status===401?'Check your staff key.':'Request failed ('+res.status+'). Check service readiness and fields.')
  return res.json()
 }
 useEffect(()=>{let active=true;show([])
  if(key)call(page).then(x=>{if(active)show(x)}).catch(e=>{if(active)say(e.message)})
  return ()=>{active=false}
 },[key,page,tick])
 async function submit(e){
  e.preventDefault();const f=e.currentTarget,data=Object.fromEntries(new FormData(f));say('')
  try{
   if(!key){await call('patients',null,data.key);login(data.key);return}
   const r=await call(page,data);f.reset();reload(x=>x+1)
   if(page==='appointments'&&!r.queued)say('Booking saved. Notification could not be queued.')
  }catch(e){say(e.message)}
 }
 return <main><header><h2>✚ Harbor Hospital</h2>{key&&<button onClick={()=>{login('');say('');go('patients')}}>Sign out</button>}</header>
 <small>TRAINING WORKSPACE · FICTIONAL DATA ONLY</small>
 {!key?<><h1>Staff sign in</h1><form onSubmit={submit}><input name="key" type="password" required placeholder="Staff key from .env"/><button>Open workspace</button></form></>:<>
 <nav>{sections.map(x=><button key={x} className={x===page?'on':''} onClick={()=>{go(x);say('')}}>{x}</button>)}</nav>
 <header><h1>{page[0].toUpperCase()+page.slice(1)}</h1><button onClick={()=>reload(x=>x+1)}>Refresh</button></header>
 {page!=='notifications'&&<form key={page} onSubmit={submit}><input name="title" required maxLength="120" placeholder={page==='appointments'?'Demo patient and doctor':'Name or reference'}/><input name="detail" maxLength="240" placeholder={page==='appointments'?'Date and time':'Details'}/><button>Add entry</button></form>}
 {rows.map(x=><article key={x.id}><strong>{x.title}</strong><span>{x.detail}</span></article>)}
 {!rows.length&&<p>No entries to display.</p>}</>}<aside role="alert">{msg}</aside></main>
}
createRoot(document.getElementById('app')).render(<Desk/>)


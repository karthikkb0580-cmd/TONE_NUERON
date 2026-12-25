
import {
 login,
 startSignup,
 resendSignup,
 verifySignup,
 completeSignup,
 authError
} from './auth-runtime/auth.js?v=1798182486'

import {createMate} from './robot.mjs?v=charcoal2'
const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)]
const art=$('#guide'),dot=$('#dot'),ring=$('#ring'),auth=$('#auth'),canvas=$('#mate')
const docks=all('.dock'),sections=all('main section'),copy=all('.intro,.storycopy')
const reduced=matchMedia('(prefers-reduced-motion: reduce)'),fine=matchMedia('(pointer:fine)'),compact=matchMedia('(max-width:800px)')
const theme=$('#theme'),isDark=()=>document.documentElement.dataset.theme==='dark'
const clamp=x=>Math.min(1,Math.max(0,x)),mix=(a,b,x)=>a+(b-a)*x,ease=x=>x*x*(3-2*x)
const samplePitch=[['Clarity',92],['Tone',88],['Pacing',78]]
const overall=Math.round(samplePitch.reduce((sum,[,value])=>sum+value,0)/samplePitch.length)
for(const dock of docks.slice(1))dock.setAttribute('role','img')
docks[1].setAttribute('aria-label','NEMU shows a sample video call waveform and flags possible sarcasm.')
docks[2].setAttribute('aria-label','NEMU shows a suggested email edit. Confirm by Friday.')
docks[3].setAttribute('aria-label','NEMU shows sample pitch feedback. Overall '+overall+' out of 100. '+samplePitch.map(([name,value])=>name+' '+value).join(', '))

function createDisplay(parent){
 const display=document.createElementNS('http://www.w3.org/2000/svg','svg')
 display.setAttribute('class','hud')
 display.setAttribute('viewBox','0 0 1000 1000')
 display.setAttribute('aria-hidden','true')
 display.innerHTML=`<g class="dial">
  <g class="call-display">
   <g stroke="#ffd2b9" stroke-width="3"><rect x="77" y="33" width="19" height="15" rx="4"/><path d="M96 38l8-4v13l-8-4"/></g>
   <text class="visor-title" x="116" y="47">TONE CHECK</text>
   ${Array.from({length:27},(_,i)=>`<path class="sound${Math.abs(13-i)<4?' peak':''}" transform="translate(${30+i*10} 102)"/>`).join('')}
   <text x="160" y="171" class="visor-message" text-anchor="middle">Possible sarcasm</text>
  </g>
  <g class="mail-display">
   <text class="visor-title" x="160" y="43" text-anchor="middle">SUGGESTED EDIT</text>
   <g class="envelope">
    <path d="M119 88l35-25q6-4 12 0l35 25"/>
    <g class="letter">
     <rect class="paper" x="128" y="62" width="64" height="49" rx="5"/>
     <path class="writing" d="M139 75h42M139 85h28"/>
    </g>
    <path d="M119 88l41 25 41-25v39q0 7-7 7h-68q-7 0-7-7z" fill="#364454"/>
    <path d="M122 131l29-23m18 0 29 23"/>
    <g class="badge">
     <circle class="success" cx="201" cy="121" r="19"/>
     <path class="tick" d="M192 121l6 6 12-13" pathLength="1" stroke-dasharray="1"/>
    </g>
   </g>
   <text class="visor-message" x="160" y="174" text-anchor="middle">Confirm by Friday</text>
  </g>
  <g class="score-display">
  <circle cx="75" cy="104" r="57" stroke-width="7" class="rail"/>
  <circle cx="75" cy="104" r="57" stroke-width="7" class="halo" transform="rotate(-90 75 104)" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/>
  <text x="74" y="113" class="digit" text-anchor="middle"></text>
  <text x="75" y="135" class="overall" text-anchor="middle">OVERALL</text>
  ${samplePitch.map(([,value],i)=>`<g transform="translate(153 ${50+55*i})">
   <text class="metric"></text>
   <text x="144" class="metric-value" text-anchor="end">${value}</text>
   <path d="M0 13H144" class="rail" stroke-width="5"/>
   <path d="M0 13H144" class="reading" stroke-width="5" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/>
  </g>`).join('')}
  </g>
 </g>`
 display.querySelectorAll('.metric').forEach((text,i)=>text.textContent=samplePitch[i][0])
 parent.append(display)
 const dial=display.querySelector('.dial'),digit=display.querySelector('.digit'),arc=display.querySelector('.halo'),bars=display.querySelectorAll('.reading')
 const sound=display.querySelectorAll('.sound'),letter=display.querySelector('.letter'),badge=display.querySelector('.badge'),check=display.querySelector('.tick')
 let last=-1,mode=0
 return (visor,seconds,still)=>{
  if(!visor){
   display.classList.remove('visible')
   dial.style.opacity='0'
   return
  }
  dial.setAttribute('transform','matrix('+visor.matrix.join(' ')+')')
  dial.style.opacity=visor.amount
  display.classList.add('visible')
  if(mode!==visor.mode){
   mode=visor.mode
   display.dataset.scene=mode
   last=-1
  }
  if(mode===1){
   const t=still?1.7:seconds
   sound.forEach((line,i)=>{
    const envelope=Math.sin(i*Math.PI/26)**.65
    const carrier=Math.sin(i*.48-t*3.1)*.53+Math.sin(i*.97+t*4.7)*.29+Math.cos(i*.16+t*6.4)*.18
    const h=(2+envelope*(6+27*Math.abs(carrier))).toFixed(1)
    line.setAttribute('d','M0 -'+h+'V'+h)
   })
   return
  }
  if(mode===2){
   const t=still?2:seconds
   const k=ease(clamp((t-.85)/.32))
   letter.setAttribute('transform','translate(0 '+(22*(1-ease(clamp((t-.38)/.53))))+')')
   badge.setAttribute('transform','translate(201 121) scale('+k+') translate(-201 -121)')
   check.setAttribute('stroke-dashoffset',1-ease(clamp((t-1.04)/.28)))
   return
  }
  const time=still?1:clamp((seconds-.43)/1.14)
  if(time===last)return
  last=time
  const fraction=1-Math.pow(1-time,3)
  digit.textContent=Math.round(overall*fraction)
  arc.setAttribute('stroke-dashoffset',100-overall*fraction)
  bars.forEach((bar,i)=>{
   const t=clamp((time-i*.105)/.77)
   bar.setAttribute('stroke-dashoffset',100-samplePitch[i][1]*(1-(1-t)**3))
  })
 }
}
const updateDisplay=createDisplay(art)
const updateLocalDisplay=docks.map((dock,i)=>i?createDisplay(dock):null)
const screens=docks.map(dock=>{
 const img=document.createElement('img'),face=document.createElement('canvas')
 img.src='nemu.png';img.alt='';face.hidden=true
 face.setAttribute('aria-hidden','true')
 dock.append(img,face)
 return {img,face}
})
let anchors=[],stage=null,chapter=-1,entered=0,banking=0,mouseX=0,mouseY=0,mx=0,my=0,rx=0,ry=0,attention=0,lastPointer=-10000,active=false,previous=0,request=0,lastDraw=-1000
let robot,epoch=performance.now(),needsPose=true
function themeLabel(){theme.title=isDark()?'Switch to light theme':'Switch to dark theme';theme.setAttribute('aria-label',theme.title)}
themeLabel()
theme.onclick=()=>{
 const next=isDark()?'light':'dark'
 document.documentElement.dataset.theme=next
 try{localStorage.setItem('tone-theme',next)}catch{}
 themeLabel();needsPose=true;queue()
}
function measure(){
 anchors=docks.map((e,i)=>{
  const b=e.getBoundingClientRect(),sec=sections[i].getBoundingClientRect()
  return {mid:sec.top+scrollY+sec.height/2,x:b.left+b.width/2,y:b.top+scrollY+b.height/2,height:sec.height,size:Math.min(b.width*1.105,innerHeight*.84)}
 })
 needsPose=true
 queue()
}
function queue(){if(!request)request=requestAnimationFrame(frame)}
function drawLocal(i,t,now,still){
 const screen=screens[i],poseTime=still||i!==chapter?2.3:Math.max(0,(now-entered)/1000)
 robot.draw({t,x:0,y:0,interest:0,fly:0,bank:0,side:i%2?1:-1,down:0,still,stage:i,dark:isDark(),poseTime},visor=>{
 updateLocalDisplay[i]?.(visor,poseTime,still)
 if(screen.face.width!==canvas.width||screen.face.height!==canvas.height){
  screen.face.width=canvas.width;screen.face.height=canvas.height
 }
 const ctx=screen.face.getContext('2d')
 ctx.clearRect(0,0,canvas.width,canvas.height);ctx.drawImage(canvas,0,0)
 screen.img.hidden=true;screen.face.hidden=false
 },i)
}
function frame(now){
 request=0
 if(!anchors.length||document.hidden||auth.open)return
 const still=reduced.matches,small=compact.matches,inline=small||still
 const dt=Math.min(.12,(now-previous)/1000)||1/60
 previous=now
 const t=still?0:(now-epoch)/1000,center=scrollY+innerHeight/2
 let k=0
 while(k<anchors.length-2&&center>anchors[k+1].mid)k++
 const raw=clamp((center-anchors[k].mid)/(anchors[k+1].mid-anchors[k].mid))
 const current=k+Math.round(raw)
 if(current!==chapter){
  chapter=current;entered=now
  sections.forEach((sec,i)=>sec.classList.toggle('focused',i===chapter))
 }
 const goal=k+ease(clamp((raw-.18)/.64))
 if(stage===null||inline||Math.abs(goal-stage)>1.17)stage=goal
 const before=stage
 stage=mix(stage,goal,1-Math.exp(-dt*18))
 if(Math.abs(stage-goal)<.0007)stage=goal
 const velocity=Math.tanh((stage-before)/dt*.78)
 const n=Math.min(anchors.length-2,Math.floor(stage)),p=stage-n
 const a=anchors[n],b=anchors[n+1],arc=sinArc(p)
 const side=mix(n%2?1:-1,n%2?-1:1,p)
 const size=mix(a.size,b.size,p)*(1-.15*arc)*(1+.10*clamp(stage))
 const posX=mix(a.x,b.x,p)
 const lift=arc*Math.min(innerHeight*.083,size*.137)
 const dx=mouseX-posX,dy=mouseY-(innerHeight/2-lift-size*.216)
 const intent=inline||!active?0:(1-ease(clamp((now-lastPointer-1600)/1200)))*(.22+.78*clamp(1-Math.hypot(dx,dy)/size))
 attention=mix(attention,intent,1-Math.exp(-dt*7))
 mx=mix(mx,Math.tanh(dx/(size*.42)),1-Math.exp(-dt*9))
 my=mix(my,Math.tanh(dy/(size*.4)),1-Math.exp(-dt*9))
 banking=mix(banking,(n%2?1:-1)*velocity,1-Math.exp(-dt*12))
 if(!inline){
  art.style.width=size+'px'
  art.style.transform='translate3d('+posX+'px,'+(-lift)+'px,0) translate(-50%,-50%)'
  art.style.setProperty('--density',.92*(1-arc))
  art.style.setProperty('--shadow',1-.48*arc)
  art.classList.add('placed')
 }
 for(let i=0;i<copy.length;i++){
  const d=(anchors[i].mid-center)/Math.max(innerHeight,anchors[i].height)
  const fade=inline?0:ease(clamp((Math.abs(d)-.19)/.34))
  copy[i].style.opacity=1-fade
  copy[i].style.translate=inline?'':('0 '+(-Math.sign(d)*fade*36)+'px')
  copy[i].style.pointerEvents=fade>.9?'none':''
 }
 const moving=arc>.001||attention>.08
 if(robot&&(needsPose||!still&&now-lastDraw>=(robot.accelerated?15:(moving?29:52)))){
  if(inline){
   const idx=anchors.reduce((best,a,i)=>Math.abs(center-a.y)<Math.abs(center-anchors[best].y)?i:best,0)
   if(needsPose)for(let i=0;i<screens.length;i++){if(i!==idx)drawLocal(i,0,now,true)}
   if(needsPose||Math.abs(anchors[idx].y-center)<innerHeight*.8)drawLocal(idx,t,now,still)
  }else{
   const poseTime=Math.max(0,(now-entered)/1000-.18)
   robot.draw({t,x:mx,y:my,interest:attention*(1-arc),fly:arc,bank:banking*arc,side,down:velocity,still,stage,dark:isDark(),poseTime},visor=>{
    updateDisplay(visor,poseTime,still)
    art.classList.add('ready')
   })
  }
  lastDraw=now;needsPose=false
 }
 rx=mix(rx,mouseX,1-Math.exp(-dt*15));ry=mix(ry,mouseY,1-Math.exp(-dt*15))
 ring.style.transform='translate3d('+rx+'px,'+ry+'px,0)'
 if(!still)queue()
}
function sinArc(p){return p===0||p===1?0:Math.sin(Math.PI*p)}
createMate(canvas).then(m=>{robot=m;epoch=entered=performance.now();needsPose=true;queue()}).catch(e=>console.warn('Showing NEMU studio render.',e))
function reset(){active=false;document.body.classList.remove('tracking');queue()}
addEventListener('pointermove',e=>{
 if(!fine.matches||reduced.matches||auth.open||e.pointerType==='touch')return
 mouseX=e.clientX;mouseY=e.clientY
 if(!active){rx=mouseX;ry=mouseY;document.body.classList.add('tracking')}
 active=true;lastPointer=performance.now();dot.style.transform='translate3d('+mouseX+'px,'+mouseY+'px,0)'
 ring.classList.toggle('over',!!e.target.closest('button'));queue()
})
document.documentElement.addEventListener('pointerleave',reset)
addEventListener('blur',reset)
addEventListener('scroll',()=>{queue()},{passive:true});addEventListener('resize',measure)
reduced.addEventListener('change',()=>{stage=null;art.classList.remove('ready');reset();measure()})
document.addEventListener('visibilitychange',queue)
new ResizeObserver(measure).observe($('main'))
document.fonts.ready.then(measure);measure()





function showAuthNotice(element, message, kind) {
    element.dataset.notice = kind
    element.setAttribute('role', 'status')
    element.setAttribute('aria-live', 'polite')
    element.textContent = message
}

const join = $('#join')
const loginForm = $('#login')
const status = join.querySelector('.join-status')
const loginStatus = $('#loginStatus')
const emailInput = join.querySelector('input[type="email"]')
const otpDetails = $('#otpDetails')
const profileDetails = $('#registerDetails')
const otpInput = $('#signupOtp')
const fullName = $('#registerName')
const phone = $('#registerPhone')
const password = $('#registerPassword')
const resendButton = $('#resendOtp')
const changeEmail = $('#changeEmail')
const countdown = $('#grantCountdown')
const joinButton = join.querySelector('button[type="submit"]')
const loginButton = $('#finish')



let busy = false
let authStage = 'email'
let signupEmail = ''
let grant = ''
let grantExpiry = 0
let timer = null

function stopTimer() {
 if (timer !== null) {
  clearInterval(timer)
  timer = null
 }
}

function setBusy(value) {
 busy = value
 joinButton.disabled = value
 loginButton.disabled = value
 resendButton.disabled = value
 changeEmail.disabled = value

 auth.setAttribute('aria-busy', String(value))
}

function setStage(value) {
 authStage = value

 otpDetails.hidden = value !== 'otp'
 profileDetails.hidden = value !== 'profile'


 changeEmail.hidden = value === 'email'

 emailInput.readOnly = value !== 'email'

 otpInput.required = value === 'otp'
 fullName.required = value === 'profile'
 phone.required = value === 'profile'
 password.required = value === 'profile'

 otpInput.disabled = value !== 'otp'
 fullName.disabled = value !== 'profile'
 phone.disabled = value !== 'profile'
 password.disabled = value !== 'profile'

 const titles = {
  email: 'Sign up',
  otp: 'Verify your email',
  profile: 'Complete your profile'
 }

 const labels = {
  email: 'Continue with email',
  otp: 'Verify email',
  profile: 'Complete registration'
 }

 const notes = {
  email: 'Your private communication workspace.',
  otp: 'Enter the verification code sent to your email.',
  profile: 'Complete your details to open your workspace.'
 }

 $('#authTitle').textContent = titles[value]
 $('#authNote').textContent = notes[value]
 joinButton.textContent = labels[value]
}

function clearForms() {
 stopTimer()

 join.reset()
 loginForm.reset()

 signupEmail = ''
 grant = ''
 grantExpiry = 0

 status.textContent = ''
 loginStatus.textContent = ''
 countdown.textContent = ''

 setBusy(false)
 setStage('email')

 loginButton.textContent = 'Continue'
}

function restartSignup(message) {
 stopTimer()

 grant = ''
 grantExpiry = 0
 signupEmail = ''

 otpInput.value = ''
 password.value = ''
 countdown.textContent = ''

 setStage('email')

 showAuthNotice(status, message, 'error')
 emailInput.focus()
}

function updateCountdown() {
 const remaining = Math.max(
  0,
  Math.ceil((grantExpiry - Date.now()) / 1000)
 )

 if (remaining === 0) {
  countdown.textContent = 'Verification expired.'

  if (!busy) {
   restartSignup(
    'Verification expired. Please request a new code.'
   )
  }

  return
 }

 const minutes = Math.floor(remaining / 60)
 const seconds = String(remaining % 60).padStart(2, '0')

 countdown.textContent =
  'Complete registration within ' + minutes + ':' + seconds
}

for (const key of ['signin', 'signup']) {
 $('#' + key).onclick = () => {
  if (busy) return

  reset()
  clearForms()

  join.hidden = key !== 'signup'
  loginForm.hidden = key !== 'signin'

  if (key === 'signin') {
   $('#authTitle').textContent = 'Sign in'
  }

  auth.showModal()

  if (key === 'signin') {
   $('#loginEmail').focus()
  } else {
   emailInput.focus()
  }
 }
}



changeEmail.onclick = () => {
 if (busy) return
 restartSignup('')
}

resendButton.onclick = async () => {
 if (busy || authStage !== 'otp') return

 setBusy(true)
 status.textContent = ''

 try {
  await resendSignup(signupEmail)

  otpInput.value = ''
  showAuthNotice(status, 'A new verification code has been sent.', 'success')
  otpInput.focus()
 } catch (error) {
  showAuthNotice(status, authError(error), 'error')
 } finally {
  setBusy(false)
 }
}

join.onsubmit = async event => {
 event.preventDefault()

 if (busy) return

 setBusy(true)
 status.textContent = ''

 try {
  if (authStage === 'email') {
   const email = emailInput.value.trim()

   joinButton.textContent = 'Sending OTP...'

   await startSignup(email)

   signupEmail = email
   emailInput.value = email

   setStage('otp')
   otpInput.focus()

  } else if (authStage === 'otp') {
   joinButton.textContent = 'Verifying...'

   const result = await verifySignup(
    signupEmail,
    otpInput.value.trim()
   )

   grant = result.registration_token
   grantExpiry = Date.now() + result.expires_in * 1000

   otpInput.value = ''

   setStage('profile')
    showAuthNotice(status, 'Email verified successfully.', 'success')

   stopTimer()
   updateCountdown()
   timer = setInterval(updateCountdown, 1000)

   fullName.focus()

  } else if (authStage === 'profile') {
   if (!grant || Date.now() >= grantExpiry) {
    restartSignup(
     'Verification expired. Please verify your email again.'
    )
    return
   }

   joinButton.textContent = 'Creating account...'

   await completeSignup({
    email: signupEmail,
    registration_token: grant,
    full_name: fullName.value.trim(),
    phone_number: phone.value.trim(),
    password: password.value
   })

   clearForms()

   window.location.replace('/dashboard')
  }

 } catch (error) {
  if (
   authStage === 'profile' &&
   error?.response?.status === 400
  ) {
   restartSignup(authError(error))
  } else {
   showAuthNotice(status, authError(error), 'error')
  }

 } finally {
  setBusy(false)
  setStage(authStage)
 }
}


loginForm.onsubmit = async event => {
 event.preventDefault()

 if (busy) return

 const email = $('#loginEmail').value.trim()
 const password = $('#loginPassword').value

 loginStatus.textContent = ''

 if (!email || !password) {
  showAuthNotice(
   loginStatus,
   'Please enter your email and password.',
   'error'
  )
  return
 }

 setBusy(true)
 loginButton.textContent = 'Signing in...'

 let authenticated = false

 try {
  await login(email, password)

  authenticated = true

  loginButton.textContent = 'Opening dashboard...'

  showAuthNotice(
   loginStatus,
   'Login successful. Opening your workspace...',
   'success'
  )

  $('#loginPassword').value = ''

  window.location.replace('/dashboard')

 } catch (error) {
  showAuthNotice(
   loginStatus,
   authError(error),
   'error'
  )
 } finally {
  if (!authenticated) {
   setBusy(false)
   loginButton.textContent = 'Continue'
  }
 }
}

auth.oncancel = event => {
 if (busy) event.preventDefault()
}

auth.onclose = () => {
 clearForms()
 measure()
 queue()
}

$('.close').onclick = () => {
 if (!busy) auth.close()
}

auth.onclick = event => {
 if (
  !busy &&
  event.target === auth &&
  !auth.matches(':hover')
 ) {
  auth.close()
 }
}

const requestedAuth =
 new URLSearchParams(window.location.search).get('auth')

if (
 requestedAuth === 'signin' ||
 requestedAuth === 'signup'
) {
 const cleanUrl = new URL(window.location.href)

 cleanUrl.searchParams.delete('auth')

 history.replaceState(
  null,
  '',
  cleanUrl.pathname + cleanUrl.search + cleanUrl.hash
 )

 $('#' + requestedAuth).click()
}


<script>
 import {api} from './api.js'
 export let onSignIn
 let mode='login',step=1,busy=false,error='',challenge='',code=''
 let name='',username='',birthDate='',email='',password='',treeStyle='oak',color='#b98764'
 function change(next){mode=next;step=1;error='';challenge='';code='';password=''}
 async function submit(){
  if(busy)return
  busy=true;error=''
  try{
   if(mode==='signup'&&step<3){step++;return}
   if(mode==='signup'&&step===3){
    const r=await api('/api/anuxeve/auth/signup-start',{method:'POST',body:{name,username,birthDate,email,password,treeStyle,color}})
    if(!/^[a-f0-9]{48}$/.test(r.challengeId))throw Error('Verification not confirmed.')
    challenge=r.challengeId;password='';step=4;return
   }
   if(mode==='reset'&&step===1){
    const r=await api('/api/anuxeve/auth/reset-start',{method:'POST',body:{email}})
    if(!/^[a-f0-9]{48}$/.test(r.challengeId))throw Error('Verification not confirmed.')
    challenge=r.challengeId;step=2;return
   }
   if(mode==='reset'){
    const r=await api('/api/anuxeve/auth/reset-verify',{method:'POST',body:{challengeId:challenge,code,password}})
    if(r.ok!==true)throw Error('Reset not confirmed.')
    change('login');error='Password changed. Sign in again.';return
   }
   const r=await api('/api/anuxeve/auth/'+(mode==='signup'?'signup-verify':'login'),{method:'POST',body:mode==='signup'?{challengeId:challenge,code}:{email,password}})
   if(!r.user?.id||!/^[a-f0-9]{64}$/.test(r.token))throw Error('Sign-in not confirmed.')
   password='';code='';onSignIn(r)
  }catch(e){error=e.message}finally{busy=false}
 }
</script>
<main class="auth-stage">
 <div class="auth-scene" aria-hidden="true"><svg viewBox="0 0 320 240"><circle cx="230" cy="67" r="32" fill="#d9b77e"/><path d="M0 180Q80 100 160 170T320 140V240H0Z" fill="#454e41"/><path d="M0 203Q110 144 200 194T320 185V240H0Z" fill="#252f29"/><path d="M158 218V108M158 153L118 113M158 137L197 90M158 174L203 145" stroke="#a27e56" stroke-width="7" stroke-linecap="round"/><g fill="#8d9b76"><ellipse cx="118" cy="109" rx="37" ry="23"/><ellipse cx="160" cy="88" rx="35" ry="30"/><ellipse cx="204" cy="92" rx="35" ry="28"/><ellipse cx="205" cy="144" rx="32" ry="24"/></g><g fill="#f4dcad"><circle cx="95" cy="95" r="3"/><circle cx="171" cy="73" r="3"/><circle cx="220" cy="101" r="3"/></g></svg></div>
 <section class="panel auth-card">
  <div class="eyebrow">A social world, growing with you</div><h1>Anuxeve</h1>
  <h2>{mode==='login'?'Welcome back':mode==='signup'?'Begin your world':'Recover your account'}</h2>
  {#if mode==='signup'}<div class="steps" aria-label={'Step '+step+' of 4'}>{#each [1,2,3,4] as n}<span class:active={n<=step}>{n}</span>{/each}</div>{/if}
  <form on:submit|preventDefault={submit}>
   {#if mode==='signup'&&step===1}
    <label>Display name<input bind:value={name} required maxlength="60" autocomplete="name"></label>
    <label>Username<input bind:value={username} required pattern="[a-zA-Z0-9_]{3,32}" autocomplete="username"></label>
    <label>Date of birth<input type="date" bind:value={birthDate} required></label><small>Adult-only migration preview.</small>
   {:else if mode==='signup'&&step===3}
    <label>Tree style<select bind:value={treeStyle}><option value="oak">Oak</option><option value="willow">Willow</option><option value="pine">Pine</option></select></label>
    <label>Avatar color<input type="color" bind:value={color}></label>
   {:else if (mode==='signup'&&step===4)||(mode==='reset'&&step===2)}
    <p>Enter the code sent to your email if the account is eligible.</p>
    <label>Verification code<input bind:value={code} inputmode="numeric" pattern="[0-9]{6}" maxlength="6" autocomplete="one-time-code" required></label>
    {#if mode==='reset'}<label>New password<input type="password" bind:value={password} minlength="15" required autocomplete="new-password"></label>{/if}
   {:else}
    <label>Email<input type="email" bind:value={email} required autocomplete="email"></label>
    {#if mode!=='reset'}<label>Password<input type="password" bind:value={password} required minlength="15" autocomplete={mode==='login'?'current-password':'new-password'}></label>{/if}
   {/if}
   {#if error}<p class="notice" role="status">{error}</p>{/if}
   <button class="primary" disabled={busy}>{busy?'Working…':mode==='login'?'Sign in':mode==='signup'&&step<3?'Continue':mode==='signup'&&step===4?'Verify account':mode==='reset'&&step===2?'Reset password':'Send code'}</button>
  </form>
  <div class="actions">{#if mode==='signup'&&step>1&&step<4}<button disabled={busy} on:click={()=>step--}>Back</button>{/if}{#if mode!=='login'}<button disabled={busy} on:click={()=>change('login')}>Sign in</button>{:else}<button disabled={busy} on:click={()=>change('signup')}>Create account</button><button disabled={busy} on:click={()=>change('reset')}>Forgot password?</button>{/if}</div>
 </section>
</main>

package app.pulse.android

import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.ime
import androidx.compose.foundation.layout.union
import androidx.compose.foundation.layout.windowInsetsPadding
import app.pulse.ui.pulseAuthoredChromeDp
import app.pulse.ui.pulseAuthoredChromeSp
import app.pulse.ui.pulseAuthoredChromeStyle
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.heightIn
import android.os.SystemClock
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.background
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.ui.Alignment
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import app.pulse.ui.pulseTabBackdrop
import androidx.compose.ui.platform.LocalContext
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Job
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

private data class SignupAvatarReview(val origin:String,val challenge:String,val color:String,val photo:String?)
private data class RecoveryChallenge(val origin:String,val email:String,val id:String,val expiresAt:Long)

/** Deliberately use ephemeral state for credentials, not saved-instance state. */
@Composable
internal fun AnuxeveProtectedOnboarding(vm:OnboardingViewModel){
    var step by remember {mutableStateOf("identity")}
    var name by remember {mutableStateOf("")}
    var username by remember {mutableStateOf("")}
    var birth by remember {mutableStateOf("")}
    var email by remember {mutableStateOf("")}
    var password by remember {mutableStateOf("")}
    var color by remember {mutableStateOf("emerald")}
    var tree by remember {mutableStateOf("oak")}
    var signup by remember {mutableStateOf<SignupAvatarReview?>(null)}
    var recovery by remember {mutableStateOf<RecoveryChallenge?>(null)}
    var recoveryWork by remember {mutableStateOf<Any?>(null)}
    var requestAt by remember {mutableStateOf(0L)}
    var verifyAt by remember {mutableStateOf(0L)}
    var recoveryNow by remember {mutableStateOf(SystemClock.elapsedRealtime())}
    var code by remember {mutableStateOf("")}
    var busy by remember {mutableStateOf(false)}
    var error by remember {mutableStateOf<String?>(null)}
    var notice by remember {mutableStateOf<String?>(null)}
    val scope=rememberCoroutineScope()
    val context=LocalContext.current
    var avatar by remember{mutableStateOf<String?>(null)}
    var avatarPreview by remember{mutableStateOf<android.net.Uri?>(null)}
    var avatarWork by remember{mutableStateOf<Job?>(null)}
    var avatarPickerTicket by remember{mutableStateOf<String?>(null)}
    val photoPicker=rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()){uri->
        val origin=avatarPickerTicket;avatarPickerTicket=null
        if(uri!=null&&step=="profile"&&!busy&&origin==app.pulse.core.PulseEndpoints.gatewayHttpUrl){
            avatarWork?.cancel()
            avatarWork=scope.launch{
                try{
                    val prepared=app.pulse.ui.media.ImagePreparation.imageToDataUrl(context,uri).getOrThrow()
                    if(step=="profile"&&origin==app.pulse.core.PulseEndpoints.gatewayHttpUrl){avatar=prepared;avatarPreview=uri}
                }catch(cancelled:CancellationException){throw cancelled}
                catch(_:Exception){if(step=="profile")error="Couldn't prepare the selected photo."}
                finally{avatarWork=null}
            }
        }
    }
    fun go(next:String){
        step=next;error=null;notice=null;code=""
        if(next=="identity"||next=="login"||next=="reset"){
            recovery=null;recoveryWork=null;password="";signup=null;avatar=null;avatarPreview=null;avatarPickerTicket=null
            avatarWork?.cancel();avatarWork=null
        }
    }
    val lifecycle=LocalLifecycleOwner.current.lifecycle
    DisposableEffect(lifecycle){
        val observer=LifecycleEventObserver{_,event->
            if(event==Lifecycle.Event.ON_STOP&&(step=="reset"||step=="resetVerify")){code="";password=""}
        }
        lifecycle.addObserver(observer)
        onDispose{lifecycle.removeObserver(observer)}
    }
    val recoveryUntil=recovery?.expiresAt ?: 0L
    LaunchedEffect(step,requestAt,verifyAt,recoveryUntil){
        while(step=="reset"||step=="resetVerify"){
            recoveryNow=SystemClock.elapsedRealtime()
            val target=listOf(requestAt,verifyAt,recoveryUntil).filter{it>recoveryNow}.minOrNull() ?: break
            delay(minOf(target-recoveryNow,1_000L))
        }
    }
    fun activeOrigin()=app.pulse.core.PulseEndpoints.gatewayHttpUrl
    fun recoverOnNewServer(){
        go("reset")
        error="The server changed. Request a new recovery code here."
    }
    fun requestRecovery(renew:Boolean){
        if(busy||SystemClock.elapsedRealtime()<requestAt)return
        val old=recovery
        if(renew&&(old==null||old.origin!=activeOrigin())){recoverOnNewServer();return}
        val address=if(renew)checkNotNull(old).email else email.trim()
        if(address.isBlank()||address.length>254||!address.contains('@')){error="Enter a valid email address.";return}
        val origin=old?.origin?.takeIf{renew} ?: activeOrigin()
        if(!origin.startsWith("https://",ignoreCase=true)){error="Password recovery requires an HTTPS server.";return}
        val started=SystemClock.elapsedRealtime()
        val operation=Any()
        recoveryWork=operation;requestAt=started+30_000;recoveryNow=started
        if(renew){recovery=null;step="reset";email=address}
        busy=true;error=null;notice=null;password="";code=""
        scope.launch{
            try{
                val receipt=vm.protectedResetStart(address,origin).getOrThrow()
                if(recoveryWork!==operation)return@launch
                if(activeOrigin()!=origin){recoverOnNewServer();return@launch}
                recovery=RecoveryChallenge(origin,address,receipt.challengeId,started+receipt.expiresInSeconds*1_000L)
                step="resetVerify"
                notice="If a recovery code can be sent, check your email. Use the code from the most recent request."
            }catch(cancelled:CancellationException){throw cancelled}
            catch(failure:Exception){
                if(recoveryWork!==operation)return@launch
                if(activeOrigin()!=origin){recoverOnNewServer();return@launch}
                val response=failure as? app.pulse.data.repository.OnboardingError
                if(response?.status==429){
                    val now=SystemClock.elapsedRealtime()
                    requestAt=maxOf(requestAt,now+(response.retryAfter ?: 30).coerceIn(1,3_600)*1_000L)
                    recoveryNow=now
                }
                error=when(response?.status){
                    400 -> "Enter a valid email address."
                    429 -> "Too many recovery requests. Wait before requesting another code."
                    else -> "Couldn’t confirm the code request. Wait before trying again."
                }
            }finally{
                if(recoveryWork===operation)recoveryWork=null
                busy=false
            }
        }
    }
    fun validPassword()=password.codePointCount(0,password.length)>=15 && password.toByteArray(Charsets.UTF_8).size<=256
    fun completeRecovery(){
        if(busy||SystemClock.elapsedRealtime()<verifyAt)return
        val binding=recovery ?: run{go("reset");return}
        if(binding.origin!=activeOrigin()){recoverOnNewServer();return}
        if(SystemClock.elapsedRealtime()>=binding.expiresAt){
            code="";password="";error="This code may have expired. Request a new recovery code.";return
        }
        if(!validPassword()){error="Use at least 15 characters and at most 256 UTF-8 bytes.";return}
        if(!Regex("^[0-9]{6}$").matches(code)){error="Enter the six-digit code.";return}
        val input=mapOf("challengeId" to binding.id,"code" to code,"password" to password)
        val operation=Any()
        recoveryWork=operation;busy=true;error=null;notice=null
        scope.launch{
            try{
                vm.protectedReset(input,binding.origin).getOrThrow()
                if(recoveryWork!==operation||recovery!=binding)return@launch
                if(activeOrigin()!=binding.origin){recoverOnNewServer();return@launch}
                go("login");notice="Password changed. Sign in again."
            }catch(cancelled:CancellationException){throw cancelled}
            catch(failure:Exception){
                if(recoveryWork!==operation||recovery!=binding)return@launch
                if(activeOrigin()!=binding.origin){recoverOnNewServer();return@launch}
                code="";password=""
                val response=failure as? app.pulse.data.repository.OnboardingError
                if(response?.status==429){
                    val now=SystemClock.elapsedRealtime()
                    verifyAt=now+(response.retryAfter ?: 30).coerceIn(1,3_600)*1_000L
                    recoveryNow=now
                }
                error=when(response?.status){
                    400 -> "Invalid or expired code. Check it or request a new one."
                    429 -> "Too many attempts. Wait before trying again."
                    else -> "Couldn’t confirm the password change. Try signing in with the new password, or request a new code."
                }
            }finally{
                if(recoveryWork===operation)recoveryWork=null
                busy=false
            }
        }
    }
    fun submit(){
        if(busy||avatarWork!=null)return
        if(step=="reset"){requestRecovery(renew=false);return}
        if(step=="resetVerify"){completeRecovery();return}
        error=null;notice=null
        when(step){
            "identity"->{
                val age=runCatching{java.time.Period.between(java.time.LocalDate.parse(birth),java.time.LocalDate.now(java.time.ZoneOffset.UTC)).years}.getOrDefault(-1)
                if(name.isBlank()||!Regex("^[a-z0-9_]{3,20}$").matches(username)||age !in 18..120){error="Enter a display name, username and valid adult date of birth.";return}
                step="credentials";return
            }
            "credentials"->{if(!validPassword()||!email.contains("@")){error="Enter a valid email and password of at least 15 characters.";return};step="profile";return}
        }
        if(step=="login"&&!validPassword()){error="Use at least 15 characters and at most 256 UTF-8 bytes.";return}
        if(step=="verify"&&!Regex("^[0-9]{6}$").matches(code)){error="Enter the six-digit code.";return}
        busy=true
        scope.launch {
            try{
                when(step){
                    "profile"->{
                        val origin=activeOrigin()
                        val selected=app.pulse.protocol.ProfileAvatarPalette.choices.getValue(color)
                        val photo=avatar
                        val r=vm.protectedStart("signup-start",mapOf("name" to name,"username" to username,"birthDate" to birth,"email" to email,"password" to password,"color" to selected,"treeStyle" to tree),origin).getOrThrow()
                        if(origin!=activeOrigin()){go("identity");error="Server changed. Restart sign up.";return@launch}
                        signup=SignupAvatarReview(origin,r.challengeId,selected,photo)
                        password="";code="";step="verify";notice="If registration is available, check your email."
                    }
                    "verify"->{
                        val reviewed=signup ?: run{go("identity");return@launch}
                        if(reviewed.origin!=activeOrigin()){go("identity");error="Server changed. Restart sign up.";return@launch}
                        vm.protectedEnter("signup-verify",mapOf("challengeId" to reviewed.challenge,"code" to code),
                            reviewed.photo,reviewed.origin,reviewed.color){
                            android.widget.Toast.makeText(context,"Account created. Add your photo from Profile.",android.widget.Toast.LENGTH_LONG).show()
                        }.getOrThrow()
                        password="";code="";avatar=null;avatarPreview=null;signup=null
                    }
                    "login"->{vm.protectedEnter("login",mapOf("email" to email,"password" to password)).getOrThrow();password=""}

                }
            }catch(e:kotlinx.coroutines.CancellationException){throw e}
            catch(e:Exception){error=e.message ?: "Account request failed. Try again."}
            finally{busy=false}
        }
    }
    val theme = app.pulse.ui.LocalPulseUiTheme.current
    val dark = app.pulse.ui.isPulseDarkTheme()
    val quiet = app.pulse.ui.LocalPulseReducedMotion.current || app.pulse.ui.LocalPulseGentleMotion.current
    val raised = app.pulse.ui.LocalPulseHighContrast.current
    // Theme is local device chrome; it never participates in a verification challenge or avatar identity.
    Box(Modifier.fillMaxSize().then(if (theme.isSeasonal) Modifier.pulseTabBackdrop(theme, dark) else Modifier)
        .windowInsetsPadding(WindowInsets.safeDrawing.union(WindowInsets.ime)), contentAlignment = Alignment.TopCenter) {
      Column(Modifier.widthIn(max = pulseAuthoredChromeDp(536f)).fillMaxWidth().verticalScroll(rememberScrollState())
          .padding(pulseAuthoredChromeDp(12f)).then(if (theme.isSeasonal) Modifier.background(MaterialTheme.colorScheme.surface,
              RoundedCornerShape(pulseAuthoredChromeDp(18f))) else Modifier).padding(pulseAuthoredChromeDp(16f)),
          verticalArrangement=Arrangement.spacedBy(pulseAuthoredChromeDp(14f))){
        Text("ANUXEVE",style=pulseAuthoredChromeStyle(MaterialTheme.typography.headlineSmall),softWrap=false,maxLines=1,color=MaterialTheme.colorScheme.primary)
        val titles=mapOf("identity" to "1 · Your identity","credentials" to "2 · Your credentials","profile" to "3 · Make it yours","verify" to "4 · Verify your email","login" to "Welcome back","reset" to "Recover your account","resetVerify" to "Choose a new password")
        Text(titles[step].orEmpty(),style=pulseAuthoredChromeStyle(MaterialTheme.typography.titleLarge),
            softWrap=false,maxLines=1,overflow=androidx.compose.ui.text.style.TextOverflow.Ellipsis,
            modifier=Modifier.semantics { heading() })
        if(step=="identity"){
            OutlinedTextField(name,{name=it.take(32)},label={Text("Display name")},singleLine=true,modifier=Modifier.fillMaxWidth())
            OutlinedTextField(username,{username=sanitizeHandleInput(it)},label={Text("Username")},singleLine=true,modifier=Modifier.fillMaxWidth())
            OutlinedTextField(birth,{birth=it.take(10)},label={Text("Date of birth (YYYY-MM-DD)")},singleLine=true,modifier=Modifier.fillMaxWidth())
            Text("Private. Adults-only preview.",style=MaterialTheme.typography.bodySmall)
        }
        if(step in setOf("credentials","login","reset"))
            OutlinedTextField(email,{email=it.take(254)},label={Text("Email")},singleLine=true,enabled=!busy,keyboardOptions=KeyboardOptions(keyboardType=KeyboardType.Email),modifier=Modifier.fillMaxWidth())
        if(step in setOf("credentials","login","resetVerify"))
            OutlinedTextField(password,{password=it.take(256)},label={Text(if(step=="resetVerify")"New password" else "Password")},enabled=!busy,singleLine=true,visualTransformation=PasswordVisualTransformation(),keyboardOptions=KeyboardOptions(keyboardType=KeyboardType.Password),modifier=Modifier.fillMaxWidth())
        if(step=="profile"){
            Text("Profile photo (optional)")
            val selectedColor=app.pulse.protocol.ProfileAvatarPalette.choices.getValue(color)
            Box(Modifier.size(pulseAuthoredChromeDp(76f))){
                app.pulse.ui.PulseAvatar(name,selectedColor,size=pulseAuthoredChromeDp(76f))
                avatarPreview?.let{uri->
                    coil.compose.AsyncImage(model=uri,contentDescription="Selected profile photo",
                        contentScale=androidx.compose.ui.layout.ContentScale.Crop,
                        modifier=Modifier.fillMaxSize().then(Modifier.clip(androidx.compose.foundation.shape.CircleShape)))
                }
            }
            Text(if(avatar!=null)"Photo selected. It saves after email verification."
                else "Use a photo or keep your initials.",style=MaterialTheme.typography.bodySmall)
            Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement=Arrangement.spacedBy(pulseAuthoredChromeDp(8f))){
                TextButton(modifier=Modifier.heightIn(min=48.dp),enabled=!busy&&avatarWork==null,onClick={
                    avatarPickerTicket=app.pulse.core.PulseEndpoints.gatewayHttpUrl
                    try{photoPicker.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly))}
                    catch(_:Exception){avatarPickerTicket=null;error="Photo picker is unavailable."}
                }){Text(if(avatar==null)"Choose photo" else "Change photo")}
                if(avatar!=null)TextButton(modifier=Modifier.heightIn(min=48.dp),enabled=!busy&&avatarWork==null,onClick={avatar=null;avatarPreview=null}){Text("Remove")}
            }
            if (avatarWork != null) {
                if (!quiet && !raised) LinearProgressIndicator(Modifier.fillMaxWidth())
                Text("Preparing profile photo…", style = MaterialTheme.typography.bodySmall)
            }
            Text("Avatar color")
            listOf("emerald","rose","amber","violet","teal","orange","pink","cyan").chunked(2).forEach { palette ->
                Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(pulseAuthoredChromeDp(8f))){
                    palette.forEach{c->FilterChip(selected=color==c,onClick={color=c},
                        modifier=Modifier.heightIn(min=48.dp),
                        label={Text(c,style=pulseAuthoredChromeStyle(MaterialTheme.typography.labelLarge),softWrap=false,maxLines=1)},enabled=!busy)}
                }
            }
            Text("Choose your tree")
            listOf("oak","willow","pine").forEach { t->FilterChip(selected=tree==t,onClick={tree=t},label={Text(t.replaceFirstChar{it.uppercase()})},enabled=!busy) }
        }
        if(step=="verify"||step=="resetVerify"){
            OutlinedTextField(code,{code=it.filter{c->c in '0'..'9'}.take(6)},label={Text("Six-digit email code")},enabled=!busy,singleLine=true,keyboardOptions=KeyboardOptions(keyboardType=KeyboardType.Number),modifier=Modifier.fillMaxWidth())
            Text("Code expires after 10 minutes.",style=MaterialTheme.typography.bodySmall)
        }
        notice?.let { CredentialStatusLine(it, failure = false) }
        error?.let { CredentialStatusLine(it, failure = true) }
        val recoveryExpired=step=="resetVerify"&&recovery?.let{recoveryNow>=it.expiresAt}==true
        val waiting=step in setOf("reset","resetVerify")&&recoveryNow<requestAt
        val verifyingWait=step=="resetVerify"&&recoveryNow<verifyAt
        if(recoveryExpired)Text("This code may have expired. Request a new code.",style=MaterialTheme.typography.bodySmall)
        if(verifyingWait)Text("Wait before checking another code.",style=MaterialTheme.typography.bodySmall)
        Button(onClick={submit()},enabled=!busy&&avatarWork==null&&!recoveryExpired&&!verifyingWait&&!(step=="reset"&&waiting),modifier=Modifier.fillMaxWidth().heightIn(min=48.dp)){
            Text(if(busy)"Working…" else when(step){"profile"->"Send verification code";"verify"->"Create account";"login"->"Sign in";"reset"->"Send recovery code";"resetVerify"->"Reset password";else->"Continue"})
        }
        when(step){
            "identity"->TextButton(onClick={go("login")},enabled=!busy){Text("Already have an account? Sign in")}
            "verify"->{
                TextButton(onClick={go("identity")},enabled=!busy){Text("Restart sign up")}
                TextButton(onClick={go("login")},enabled=!busy){Text("Already have an account? Sign in")}
            }
            "login"->{TextButton(onClick={go("identity")},enabled=!busy){Text("Create account")};TextButton(onClick={go("reset")},enabled=!busy){Text("Forgot password?")}}
            "resetVerify"->{
                TextButton(onClick={requestRecovery(renew=true)},enabled=!busy&&!waiting){Text("Request a new code")}
                TextButton(onClick={go("reset")},enabled=!busy){Text("Edit email")}
                TextButton(onClick={go("login")},enabled=!busy){Text("Back to sign in")}
            }
            "credentials","profile"->TextButton(onClick={go(if(step=="profile")"credentials" else "identity")},enabled=!busy){Text("Back")}
            else->TextButton(onClick={go("login")},enabled=!busy){Text("Back to sign in")}
        }
        AnuxeveLegalLinks(activeOrigin())
        if(waiting)Text("Wait briefly before requesting another code.",style=MaterialTheme.typography.bodySmall)
      }
    }
}

@Composable
private fun CredentialStatusLine(message: String, failure: Boolean) {
    val scheme = MaterialTheme.colorScheme
    val ink = if (failure) scheme.error else scheme.tertiary
    Surface(color = scheme.surface, shape = RoundedCornerShape(12.dp),
        border = BorderStroke(if (app.pulse.ui.LocalPulseHighContrast.current) 2.dp else 1.dp, ink.copy(alpha = .72f))) {
        Row(Modifier.fillMaxWidth().padding(10.dp).semantics(mergeDescendants = true) {},
            verticalAlignment = Alignment.Top, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Icon(if (failure) app.pulse.ui.PulseIcons.Alert else app.pulse.ui.PulseIcons.Info,
                contentDescription = if (failure) "Problem" else "Information", tint = ink, modifier = Modifier.size(18.dp))
            Text(message, style = MaterialTheme.typography.bodyMedium, color = scheme.onSurface)
        }
    }
}

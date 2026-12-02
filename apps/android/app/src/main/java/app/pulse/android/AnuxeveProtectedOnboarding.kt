package app.pulse.android

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.launch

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
    var challenge by remember {mutableStateOf("")}
    var code by remember {mutableStateOf("")}
    var busy by remember {mutableStateOf(false)}
    var error by remember {mutableStateOf<String?>(null)}
    var notice by remember {mutableStateOf<String?>(null)}
    val scope=rememberCoroutineScope()
    fun go(next:String){step=next;error=null;notice=null;code="";if(next=="identity"||next=="login"||next=="reset"){password="";challenge=""}}
    fun validPassword()=password.codePointCount(0,password.length)>=15 && password.toByteArray(Charsets.UTF_8).size<=256
    fun submit(){
        if(busy)return
        error=null;notice=null
        when(step){
            "identity"->{
                val age=runCatching{java.time.Period.between(java.time.LocalDate.parse(birth),java.time.LocalDate.now(java.time.ZoneOffset.UTC)).years}.getOrDefault(-1)
                if(name.isBlank()||!Regex("^[a-z0-9_]{3,20}$").matches(username)||age !in 18..120){error="Enter a display name, username and valid adult date of birth.";return}
                step="credentials";return
            }
            "credentials"->{if(!validPassword()||!email.contains("@")){error="Enter a valid email and password of at least 15 characters.";return};step="profile";return}
        }
        if(step in setOf("login","resetVerify")&&!validPassword()){error="Use at least 15 characters and at most 256 UTF-8 bytes.";return}
        if(step in setOf("verify","resetVerify")&&!Regex("^[0-9]{6}$").matches(code)){error="Enter the six-digit code.";return}
        busy=true
        scope.launch {
            try{
                when(step){
                    "profile"->{
                        val r=vm.protectedStart("signup-start",mapOf("name" to name,"username" to username,"birthDate" to birth,"email" to email,"password" to password,"color" to color,"treeStyle" to tree)).getOrThrow()
                        challenge=r.challengeId;password="";code="";step="verify";notice="If registration is available, check your email."
                    }
                    "verify"->{vm.protectedEnter("signup-verify",mapOf("challengeId" to challenge,"code" to code)).getOrThrow();password="";code=""}
                    "login"->{vm.protectedEnter("login",mapOf("email" to email,"password" to password)).getOrThrow();password=""}
                    "reset"->{challenge=vm.protectedStart("reset-start",mapOf("email" to email)).getOrThrow().challengeId;step="resetVerify";notice="If an account exists, check your email."}
                    "resetVerify"->{vm.protectedReset(mapOf("challengeId" to challenge,"code" to code,"password" to password)).getOrThrow();go("login");notice="Password changed. Sign in again."}
                }
            }catch(e:kotlinx.coroutines.CancellationException){throw e}
            catch(e:Exception){error=e.message ?: "Account request failed. Try again."}
            finally{busy=false}
        }
    }
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).statusBarsPadding().navigationBarsPadding().imePadding().padding(24.dp),
        verticalArrangement=Arrangement.spacedBy(14.dp)){
        Text("ANUXEVE",style=MaterialTheme.typography.headlineSmall,color=MaterialTheme.colorScheme.primary)
        val titles=mapOf("identity" to "1 · Your identity","credentials" to "2 · Your credentials","profile" to "3 · Make it yours","verify" to "4 · Verify your email","login" to "Welcome back","reset" to "Recover your account","resetVerify" to "Choose a new password")
        Text(titles[step].orEmpty(),style=MaterialTheme.typography.titleLarge)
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
            Text("Avatar color")
            listOf("emerald","rose","amber","violet","teal","orange","pink","cyan").chunked(2).forEach { palette ->
                Row(horizontalArrangement=Arrangement.spacedBy(8.dp)){palette.forEach{c->FilterChip(selected=color==c,onClick={color=c},label={Text(c)},enabled=!busy)}}
            }
            Text("Choose your tree")
            listOf("oak","willow","pine").forEach { t->FilterChip(selected=tree==t,onClick={tree=t},label={Text(t.replaceFirstChar{it.uppercase()})},enabled=!busy) }
        }
        if(step=="verify"||step=="resetVerify"){
            OutlinedTextField(code,{code=it.filter{c->c in '0'..'9'}.take(6)},label={Text("Six-digit email code")},enabled=!busy,singleLine=true,keyboardOptions=KeyboardOptions(keyboardType=KeyboardType.Number),modifier=Modifier.fillMaxWidth())
            Text("Code expires after 10 minutes.",style=MaterialTheme.typography.bodySmall)
        }
        notice?.let{Text(it,style=MaterialTheme.typography.bodySmall)}
        error?.let{Text(it,color=MaterialTheme.colorScheme.error)}
        Button(onClick={submit()},enabled=!busy,modifier=Modifier.fillMaxWidth().height(48.dp)){
            Text(if(busy)"Working…" else when(step){"profile"->"Send verification code";"verify"->"Create account";"login"->"Sign in";"reset"->"Send recovery code";"resetVerify"->"Reset password";else->"Continue"})
        }
        when(step){
            "identity"->TextButton(onClick={go("login")},enabled=!busy){Text("Already have an account? Sign in")}
            "login"->{TextButton(onClick={go("identity")},enabled=!busy){Text("Create account")};TextButton(onClick={go("reset")},enabled=!busy){Text("Forgot password?")}}
            "credentials","profile"->TextButton(onClick={go(if(step=="profile")"credentials" else "identity")},enabled=!busy){Text("Back")}
            else->TextButton(onClick={go(if(step=="verify")"identity" else "login")},enabled=!busy){Text(if(step=="verify")"Restart sign up" else "Back to sign in")}
        }
    }
}

"""Genuine native Android UI inventory; actual app route, disposable guest and local fixture only."""
import json, pathlib, re, sys, struct, time, datetime, hashlib, traceback, xml.etree.ElementTree as ET, zlib
from types import SimpleNamespace
sys.path.insert(0,str(pathlib.Path("apps/android/ci").resolve()))
import reference_review as q
import zlib,struct,statistics
class NativePng:
    """Decode the non-interlaced 8-bit RGB(A) emitted by Android screencap; no optional packages."""
    def __init__(self,b):
        if b[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError('OS returned no PNG')
        pos=8;data=[];head=None
        while pos+12<=len(b):
            n=struct.unpack_from('>I',b,pos)[0];typ=b[pos+4:pos+8];v=b[pos+8:pos+8+n]
            if len(v)!=n or pos+12+n>len(b) or (zlib.crc32(typ+v)&0xffffffff)!=struct.unpack_from('>I',b,pos+8+n)[0]:raise ValueError('Invalid PNG chunk')
            pos+=12+n
            if typ==b'IHDR':head=struct.unpack('>IIBBBBB',v)
            if typ==b'IDAT':data.append(v)
            if typ==b'IEND':break
        if head is None:raise ValueError('Missing PNG header')
        w,h,depth,kind,comp,fil,inter=head
        if depth!=8 or kind not in (2,6) or comp or fil or inter or w*h>3500000 or not w or not h:raise ValueError('Unexpected native frame format')
        self.size=(w,h);self.channels=3 if kind==2 else 4
        stride=w*self.channels
        de=zlib.decompressobj();raw=de.decompress(b''.join(data),h*(stride+1)+1)
        if len(raw)!=h*(stride+1) or not de.eof:raise ValueError('Invalid native pixel length')
        self.rows=[];prior=bytearray(stride);p=0
        for y in range(h):
            f=raw[p];p+=1
            row=bytearray(raw[p:p+stride]);p+=stride
            if f==1:
                for x in range(self.channels,stride):row[x]=(row[x]+row[x-self.channels])&255
            elif f==2:
                row=bytearray((a+b)&255 for a,b in zip(row,prior))
            elif f==3:
                for x in range(stride):row[x]=(row[x]+(((row[x-self.channels] if x>=self.channels else 0)+prior[x])>>1))&255
            elif f==4:
                for x in range(stride):
                    a=row[x-self.channels] if x>=self.channels else 0;u=prior[x];c=prior[x-self.channels] if x>=self.channels else 0
                    z=a+u-c;aa=abs(z-a);bb=abs(z-u);cc=abs(z-c)
                    row[x]=(row[x]+(a if aa<=bb and aa<=cc else u if bb<=cc else c))&255
            elif f!=0:raise ValueError('Unknown native PNG row filter')
            self.rows.append(row);prior=row
    def pixel(self,x,y):
        r=self.rows[y];p=x*self.channels;return (r[p],r[p+1],r[p+2])
    def region(self,x,y,xx,yy):
        return (self.pixel(i,j) for j in range(y,yy) for i in range(x,xx))
    def nonblank(self):
        w,h=self.size;v=[self.pixel(x,y) for y in range(0,h,max(1,h//100)) for x in range(0,w,max(1,w//60))]
        return max(statistics.pstdev(c) for c in zip(*v))>=5
group=sys.argv[1];out=pathlib.Path('evidence')/group;out.mkdir(parents=True,exist_ok=True)
q.a=SimpleNamespace(output=out,expect_clear_draft=False)
idx={'platform':'Android; AOSP API 34 emulator; not Samsung hardware','group':group,'scenes':{},'routes':{}}
idx['product']=(pathlib.Path('evidence')/'source.txt').read_text().strip()
def dump(): (out/'manifest.json').write_text(json.dumps(idx,indent=2))
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def labels(node):return q.labels(node)
def hits(tree,label):
    return [n for n in tree.iter('node') if label in labels(n) and box(n) and n.get('visible-to-user')!='false']
def box(n):
    c=list(map(int,re.findall(r'-?\d+',n.get('bounds',''))))
    if len(c)==4 and c[2]>c[0] and c[3]>c[1]:return c
def pick(tree,label,last=False):
    ns=hits(tree,label)
    if not ns:return None
    # Prefer the actionable merged native control over a text-only descendant.
    live=[n for n in ns if n.get('clickable')=='true' and n.get('enabled','true')=='true']
    if not live:live=[n for n in ns if n.get('enabled','true')=='true'] or ns
    return live[-1] if last else live[0]
def exists(tree,label):return bool(hits(tree,label))
def wait(*names,timeout=16):
    end=time.monotonic()+timeout;tree=None
    while time.monotonic()<end:
        tree=q.screen(timeout=7)
        if all(exists(tree,s) for s in names):return tree
    raise AssertionError('Expected '+repr(names)+'; visible '+str([labels(n) for n in tree.iter('node') if labels(n)][:50]))
def touch_node(n):
    if n is None or n.get('enabled','true')!='true':raise AssertionError('No enabled native target')
    x,y,xx,yy=box(n);q.adb('shell','input','tap',str((x+xx)//2),str((y+yy)//2));time.sleep(.3)
def tap(label,last=False):touch_node(pick(wait(label),label,last=last))
def scroll(up=True):
    # Scroll within the currently open native content, never at the OS edges.
    q.adb('shell','input','swipe','585','1830' if up else '810','585','833' if up else '1755','370')
def seek(label,limit=4,up=True):
    for i in range(limit+1):
        t=q.screen(timeout=9)
        if exists(t,label):return t
        if i<limit:scroll(up)
    raise AssertionError('Could not scroll to '+label)
def select(label,up=True,last=False):touch_node(pick(seek(label,up=up),label,last=last))
def home():
    q.adb('shell','am','force-stop',q.PKG);q.launch_native()
    for _ in range(7):
        t=q.screen(timeout=14)
        if exists(t,'Open group Field Notes Crew'):return
        if exists(t,'Enter demo as Anuxeve Demo'):touch_node(pick(t,'Enter demo as Anuxeve Demo'));continue
        if q.deny_startup_permission(t):continue
        if exists(t,'Instant Chat'):touch_node(pick(t,'Instant Chat'))
        else:q.back()
    wait('Open group Field Notes Crew',timeout=15)
def feed():home();tap('Updates');wait('Update draft','Valley after dusk',timeout=30)
def detail():
    feed();select('Reply');wait('Write a reply','Post',timeout=20)
def editor():feed();tap('Open full update editor');wait('Add part')
def close():q.back()
def rooted(id_,name,fn):
    try: fn();idx['routes'][name]='completed'
    except Exception as exc:
        idx['routes'][name]=repr(exc)[:850]
        if str(id_).zfill(2) not in idx['scenes']:idx['scenes'][str(id_).zfill(2)]={'name':name,'captured':False,'reason':repr(exc)[:350]}
    dump()
def screen_secure():
    s=q.adb('shell','dumpsys','window','windows')
    focus=re.search(r'mCurrentFocus=Window\{([^\s]+)',s)
    if not focus:
        focus=re.search(r'mCurrentFocus=Window\{([^\s]+)',q.adb('shell','dumpsys','window','displays'))
    if not focus:return None
    target=focus.group(1)
    part=next((z for z in re.split(r'(?m)(?=^\s*Window #\d+ Window\{)',s) if re.search(r'Window #\d+ Window\{'+re.escape(target)+r'\s',z)),None)
    if not part:return None
    if re.search(r'\bFLAG_SECURE\b|\bSECURE\b',part):return True
    for m in re.finditer(r'\bfl=(?:0x|#)([0-9a-fA-F]+)\b',part):
        if int(m.group(1),16)&8192:return True
    return False
def save(i,title,*guards,system=False):
    key=f'{i:02}';t=wait(*guards,timeout=16)
    if screen_secure() is True:raise RuntimeError('Native window protected; no screenshot')
    if i in (36,37):raise RuntimeError('Protected contact route; no screenshot')
    pkgs={node.get('package','') for node in t.iter('node')}
    if not system and q.PKG not in pkgs:raise AssertionError('App not in foreground')
    if system and not any(('documentsui' in p or 'providers.media' in p or 'photopicker' in p or 'permissioncontroller' in p) for p in pkgs):
        raise AssertionError('System media/files surface not confirmed')
    b=q.adb('exec-out','screencap','-p',binary=True)
    if i in (7,8):
        post_tree=q.screen(timeout=7)
        if not all(exists(post_tree,x) for x in guards):raise RuntimeError('Story changed during capture')
    im=NativePng(b)
    if im.size!=(1170,2535) or len(b)<14000 or not im.nonblank():
        raise RuntimeError('Empty or unavailable genuine display capture')
    dh=hashlib.sha256(b).hexdigest()
    if any(s.get('sha256')==dh for s in idx['scenes'].values()):raise RuntimeError('Duplicate screenshot rejected')
    file=out/(key+'.png');file.write_bytes(b);(out/(key+'.xml')).write_bytes(ET.tostring(t))
    idx['scenes'][key]={'name':title,'captured':True,'sha256':dh,'bytes':len(b),'size':im.size,'utc':utc(),'guards':guards,'system':system,'png':file.name};dump()
def sys_capture(i,title,patterns):
    end=time.monotonic()+19
    while time.monotonic()<end:
        t=q.screen(timeout=8);available=[x for x in patterns if exists(t,x)]
        if available:save(i,title,available[0],system=True);return
    raise AssertionError('System picker anchors not observed')
def exact_input(label,text):
    tap(label);q.adb('shell','input','text',text.replace(' ','%s'))
def media_tools():feed();tap('Add photos or video to an update');wait('Choose from Photos','Browse Files')
def groupA():
    def main():feed();save(1,'Updates: For You','Valley after dusk','Update draft','The last light found the valley before we did.')
    def following():feed();tap('Following');save(2,'Following','Street at dawn','Two frames from the walk to the studio.')
    def search():feed();tap('Feed preferences');tap('Search public updates');wait('Words or a phrase');exact_input('Words or a phrase','valley');tap('Search');save(3,'Search public Updates','Search public updates','The last light found the valley before we did.')
    def draft():feed();exact_input('Update draft','The valley looks different tonight');save(4,'Inline draft focused','Review post','Not posted.','The valley looks different tonight')
    def sources():media_tools();save(5,'Media source options','Add media','Choose from Photos','Browse Files')
    for n,t,fn in [(1,'For You feed',main),(2,'Following feed',following),(3,'Public Updates search',search),(4,'Focused inline draft',draft),(5,'Media sources',sources)]:rooted(n,t,fn)
def groupB():
    def stories():feed();tap('Stories');wait('History','Add a story','Mira Sen')
    def history():stories();tap('History');wait('Story history','Yours','Viewed')
    def rail():stories();save(6,'Live Stories','History','Add a story','Your story','Mira Sen')
    def opened():stories();tap('Nico Vale');save(7,'Opened signed synthetic Story','A new field note','Close stories')
    def replay():history();tap('Viewed');tap('Street lights after rain');save(8,'Exact second Story from history','Street lights after rain','Close stories')
    def viewed():history();tap('Viewed');save(9,'Viewed live Story history','Street lights after rain','Valley in the blue hour')
    def yours():history();save(10,'Your live Story history','Notes from my desk','Story history')
    for n,t,fn in [(6,'Live Stories',rail),(7,'Opened Story',opened),(8,'Exact second Story replay',replay),(9,'Viewed history',viewed),(10,'Yours history',yours)]:rooted(n,t,fn)
def groupC():
    def post():detail();save(11,'Single post detail','Post','Valley after dusk','Write a reply')
    def lightbox():feed();tap('Valley after dusk');save(12,'Single photo lightbox','Photo','Valley after dusk','Close')
    def multi():feed();seek('Street at dawn');seek('Next');save(13,'Multi-photo post','Street at dawn','Next','01 / 02')
    def second():feed();select('Street at dawn');tap('Next');save(14,'Second image of different post','Photo','Dune shadows','2 of 2')
    def more():feed();tap('More update actions');save(15,'Post actions','Keep my place','Save privately','Hide post')
    for n,t,fn in [(11,'Post detail',post),(12,'Single photo',lightbox),(13,'Multi-photo post',multi),(14,'Second gallery photo',second),(15,'Post actions',more)]:rooted(n,t,fn)
def groupD():
    def thread():detail();select('Reply actions');save(16,'Replies and discussion actions','I can see the light change.','Hide reply actions','Replies go to the original post. Replies to individual replies aren’t supported.')
    def reply():detail();tap('Write a reply');save(17,'Original-post reply editor','Write your reply…','Reply','Close')
    def open_share(option):
        feed();select('Repost');wait('Quote');tap(option,last=True);wait('Close')
    def repost():open_share('Repost');save(18,'Repost confirmation','Repost','Share the original post with your audience.','Close')
    def quote():open_share('Quote');save(19,'Quote composer','Quote update','Add your thoughts…','Close')
    def like():feed();select('Like');save(20,'Private reaction on post','Liked','Reply','Repost')
    for n,t,fn in [(16,'Discussion',thread),(17,'Root reply',reply),(18,'Review repost',repost),(19,'Quote composer',quote),(20,'Private reaction',like)]:rooted(n,t,fn)
def groupE():
    def full():editor();save(21,'Full update composer','Write an update','What’s happening?','Add part')
    def part():editor();tap('Add part');select('Continue Part 2');q.adb('shell','input','text','Night%sedition');q.back();save(22,'A second draft part','Part 2','Night edition','Remove')
    def emoji():editor();tap('Add part');select('Append emoji to Part 2');save(23,'Emoji for an individual part','Emoji','Search emoji','Close')
    def photos():media_tools();tap('Choose from Photos');sys_capture(24,'Android system photo picker',('Photos','Albums','Recent','Select photos'))
    def files():media_tools();tap('Browse Files');sys_capture(25,'Android system file picker',('Recent','Downloads','Open from','Images'))
    for n,t,fn in [(21,'Full composer',full),(22,'Queued part',part),(23,'Per-part emoji',emoji),(24,'System Photos',photos),(25,'System Files',files)]:rooted(n,t,fn)
def anyguard(*alternatives,timeout=16):
    until=time.monotonic()+timeout
    while time.monotonic()<until:
        t=q.screen(timeout=7)
        for s in alternatives:
            if exists(t,s):return s
    raise AssertionError('Expected one of '+repr(alternatives))
def chats():home();wait('Chats','Open group Field Notes Crew')
def crew():chats();tap('Open group Field Notes Crew');wait('Open group information for Field Notes Crew','Open message tools')
def direct():chats();tap('Open chat with Mira Sen');wait('Open contact profile for Mira Sen','Open message tools')
def stickerroom():chats();tap('Open chat with Nico Vale');wait('Sticker: paw','Open message tools')
def groupinfo():crew();tap('Open group information for Field Notes Crew');wait('Group info','Field Notes Crew')
def menu():
    chats()
    t=q.screen(timeout=8)
    v=next((x for n in t.iter('node') for x in labels(n) if x=='More options' or x.startswith('More options,')),None)
    if not v:raise AssertionError('Missing actual overflow')
    tap(v);wait('New chat','Archived')
def pr():chats();tap('Profile');wait('Anuxeve Demo','Edit profile')
def prefs():feed();tap('Feed preferences');wait('Search public updates','Following and muted accounts')
def settings():menu();tap('Settings');wait('Settings','Appearance')
def grp1():
    def inbox():
        feed();tap('Instant Chat');wait('Chats','Open group Field Notes Crew');save(26,'Chats and five destinations','Chats','Open group Field Notes Crew','Open chat with Mira Sen','Instant Chat','Profile')
    def search():chats();tap('Search chats and messages');save(27,'Search chats and messages','Cancel search','Search chats and messages')
    def result():chats();tap('Search chats and messages');exact_input('Search chats and messages','Mira');save(28,'Chat search results','Open chat with Mira Sen','Clear search','Chats in your inbox')
    def dm():direct();save(29,'Direct conversation','Open contact profile for Mira Sen','Open message tools','Camera')
    def tools():direct();tap('Open message tools');save(30,'Native message tools','Close attachments',anyguard('Photo','Sticker','Document','Camera'))
    def collapsed():crew();save(31,'Collapsed received photo album','Album of 3 photos','3 thumbnails loaded','Open message tools')
    def expanded():crew();tap('Album of 3 photos');seek('Collapse 3 photos');save(32,'Expanded photo album','Collapse 3 photos','Shared photo')
    def light():crew();tap('Album of 3 photos');select('Shared photo');save(33,'Expanded native photo','Close photo','Photo')
    def transparent():stickerroom();save(34,'Backgroundless sticker in chat','Nico Vale','Sticker: paw','Open message tools')
    def picker():stickerroom();tap('Open message tools');q.expose_scroll_target('Sticker','Close attachments');tap('Sticker');tap('Nature');save(35,'Native sticker pack','Stamps','Nature','Send paw stamp from Nature')
    return [(26,'Chat inbox',inbox),(27,'Chat search',search),(28,'Chat search results',result),(29,'Direct chat',dm),(30,'Chat tools',tools),(31,'Collapsed album',collapsed),(32,'Expanded album',expanded),(33,'Room photo lightbox',light),(34,'Received sticker',transparent),(35,'Sticker picker',picker)]
def grp2():
    def restricted(i):
        def fn():raise RuntimeError('Protected contact/media destination deliberately not captured. The production privacy rule is unchanged.')
        return fn
    def notice():groupinfo();seek('Mute notifications',limit=10);save(38,'Group notification settings','Mute notifications',anyguard('8h','1w','Always'))
    def bookmarks():
        menu();tap('Saved')
        save(39,'Saved message library',anyguard('0 saved messages','No cached saved messages. Connect to refresh your library.','Long-press a message in any chat and choose Save message.','Could not refresh · Retry'))
    def group():groupinfo();save(40,'Group information','Group info','Field Notes Crew')
    def calls():chats();tap('Call');save(41,'Native call history; synthetic entries only','Calls','Close calls',anyguard('Mira Sen','Nico Vale','Tess Park'))
    def archived():menu();tap('Archived');save(42,'Archived chat list','Archived','Muted here - a new message moves a chat back to your inbox','Lena Ray')
    def newchat():menu();tap('New chat');save(43,'New chat recipient selector','New chat','Search people…')
    def explore():chats();tap('Explore');save(44,'Explore directory','Explore','New group','Find by name or @username')
    def profile():pr();save(45,'My profile','Anuxeve Demo','Edit profile','Settings')
    def edit():pr();tap('Edit profile');save(46,'Edit profile','Edit profile','Display name','Bio')
    def root():settings();save(47,'Native settings overview','Settings','Appearance',anyguard('Notifications','Privacy & Security','Account'))
    def appearance():settings();select('Appearance');save(48,'Appearance','Appearance','Light / dark','App appearance')
    def notifications():settings();select('Notifications');save(49,'Notification settings','Notifications','Incoming sound','Message previews')
    def privacy():settings();select('Privacy & Security');save(50,'Privacy and security','Privacy & Security',anyguard('Read receipts','Private account'))
    return [(36,'Protected direct contact',restricted(36)),(37,'Protected shared media',restricted(37)),(38,'Chat notifications',notice),(39,'Saved messages',bookmarks),(40,'Group information',group),(41,'Call history',calls),(42,'Archived chats',archived),(43,'New chat selector',newchat),(44,'Explore',explore),(45,'My profile',profile),(46,'Edit profile',edit),(47,'Settings',root),(48,'Appearance',appearance),(49,'Notifications',notifications),(50,'Privacy',privacy)]
def extra():
    def p():prefs();save(51,'Updates feed preferences','Feed preferences','Your interests','Search public updates')
    def saved():prefs();select('Open saved updates');save(52,'Privately saved Updates','Saved updates','Back to feed','Valley after dusk')
    def follows():prefs();select('Following and muted accounts');save(53,'Manage Following','Following and muted accounts','Mira Sen','Unfollow')
    def muted():prefs();select('Following and muted accounts');tap('Muted');save(54,'Manage muted accounts','Following and muted accounts','Ari Cruz','Unmute')
    def activity():prefs();select('Activity on your updates');save(55,'Updates activity list','Activity on your updates','Unread only','replied to your update')
    def reports():prefs();select('Reports I filed');save(56,'Reports filed by the viewer','Reports I filed','Close','Refresh')
    def cases():prefs();select('My moderation cases');save(57,'Moderation cases','My moderation cases','Update ending own_case','Close')
    def ranking():prefs();select('Ranking and privacy');save(58,'Native ranking preferences','Ranking and privacy','Preferred feed languages','Save choices')
    return [(51,'Feed preferences',p),(52,'Saved Updates',saved),(53,'Following accounts',follows),(54,'Muted accounts',muted),(55,'Updates activity',activity),(56,'Filed reports',reports),(57,'Moderation cases',cases),(58,'Ranking and privacy',ranking)]
def preferences():feed();tap('Feed preferences');wait('Search public updates')
def story():feed();tap('Stories');tap('Add a story');save(59,'Native Story composer, text mode','New status','Type your status…','Close composer')
def trending():
    preferences();tap('Search public updates');tap('Browse rising public topics');wait('Rising public topics','Show rising topics')
def trend():trending();tap('Show rising topics');save(60,'Rising public topics','Rising public topics','Nature','Art')
def topic():trending();tap('Show rising topics');tap('Nature');save(61,'Public topic posts','Nature','Back to topics','The last light found the valley before we did.')
def topicnote():
    trending();tap('Show rising topics');tap('Nature');tap('The last light found the valley before we did.')
    save(62,'Public post in selected topic','Public update','Back to topic posts','Valley after dusk')
def activity():
    preferences();tap('Activity on your updates');tap('replied to your update')
    save(63,'Activity detail','Activity detail','Your update','The next frame is my favourite.')
def case():
    preferences();tap('My moderation cases');select('Update ending own_case')
    save(64,'Review own moderation case','My update case','Why should this hold be reviewed?')
def author():
    feed();tap('More update actions');select('Following options · Mira Sen')
    save(65,'Author following options','Following in Updates','You follow this account in Updates.','Done')
def report():
    feed();tap('More update actions');select('Report update')
    save(66,'Unsent post report form','Report update','Details (optional)','Cancel')
def own():
    feed();t=seek('Field notes from my studio.',limit=12)
    # Locate the owning post's own overflow rather than a preceding row's button.
    body=box(pick(t,'Field notes from my studio.'))
    menus=[(box(n),n) for n in hits(t,'More update actions') if box(n)[1]<body[1]]
    if not menus:raise RuntimeError('No overflow above the owned row')
    touch_node(max(menus,key=lambda v:v[0][1])[1]);tap('Manage your update')
    save(67,'Owner post editor, read only','Your update','Caption','Field notes from my studio.')
def labels_():
    editor();select('Add language or topics');save(68,'Post language and topics','Post labels','Find a language by name or tag','Use on this post')
def saved_():
    editor();select('Saved draft');select('Manage saved copy');save(69,'Review saved draft','Review saved copy','Audience: Connections','Light on the last stretch.')
def check_clock(path,expect_dark):
    im=NativePng(path.read_bytes())
    assert im.size==(1170,2535)
    # Time glyphs on the left of the real 24dp Android status bar. Sample the neighboring
    # interior of the same top edge for the actual surface; no chrome is drawn by this test.
    px_per_dp=3
    pixels=list(im.region(10*px_per_dp,3*px_per_dp,54*px_per_dp,22*px_per_dp))
    field=list(im.region(115*px_per_dp,3*px_per_dp,130*px_per_dp,22*px_per_dp))
    def lum(rgb):
        v=[c/255 for c in rgb]
        z=[c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in v]
        return .2126*z[0]+.7152*z[1]+.0722*z[2]
    g=sorted(lum(p) for p in pixels);bg=sorted(lum(p) for p in field)[len(field)//2]
    fg=g[len(g)//50] if expect_dark else g[-max(1,len(g)//50)]
    ratio=(max(fg,bg)+.05)/(min(fg,bg)+.05)
    return {'contrast':round(ratio,3),'backgroundLuminance':round(bg,3),'foregroundLuminance':round(fg,3),'dark':fg<bg}


def analyze():
    for i,dark in ((1,True),(26,False)):
        p=out/(f'{i:02}.png')
        if p.exists():
            met=check_clock(p,dark);idx['systemClock']={'scene':i,**met,'passes':met['contrast']>=4.5 and met['dark']==dark}
    if (out/'13.xml').exists():
        tree=ET.parse(out/'13.xml').getroot();pic=box(pick(tree,'Street at dawn'));nxt=box(pick(tree,'Next'))
        if pic and nxt:idx['galleryGeometry']={'media':pic,'next':nxt,'nonoverlapping':nxt[1]>=pic[3]-2}
    if (out/'01.xml').exists():
        tree=ET.parse(out/'01.xml').getroot();idx['duplicateWriter']=exists(tree,'Write an update')
    dump()
def own_initial():
    home();tap('Updates');t=wait('Field notes from my studio.','Anuxeve Demo','Update draft')
    field=box(pick(t,'Field notes from my studio.'))
    menus=[(box(n),n) for n in hits(t,'More update actions') if box(n)[1]<field[1]]
    if not menus:raise AssertionError('Owned row has no standard post menu')
    touch_node(max(menus,key=lambda x:x[0][1])[1]);tap('Manage your update')
    save(67,'Native editor for the original synthetic signed-in author (no edits saved)','Your update','Caption','Field notes from my studio.','Save changes')
def clear_gallery_footer():
    home();tap('Updates');wait('Update draft');tap('Following');wait('Street at dawn','Two frames from the walk to the studio.')
    title='Street at dawn'
    trace=[]
    for attempt in range(44):
        t=q.screen(timeout=8);th=hits(t,title);nx=hits(t,'Next')
        # The lower navigation begins around 2204 native pixels; require more than
        # 130 px of air above it before declaring either previous/next really usable.
        if nx and th:
            nn=next((n for n in nx if n.get('text')=='Next'),nx[0]);bb=box(nn)
            if 400<bb[1] and bb[3]<2050:
                save(13,'Two-photo inline post, paging control fully above native navigation',title,'Next','01 / 02')
                tap('Next');save(73,'Second image in the same inline gallery, no lightbox switch','Dune shadows','02 / 02','Previous')
                tap('Previous');wait(title,'01 / 02');return
        vv=[n.get('text') for n in t.iter('node') if n.get('text')]
        reverse=not th and any(v in vv for v in ['A quieter corner of the studio today.','Field notes from my studio.'])
        # An actual user finger drag inside the scrolling list. Native measurement,
        # not an arbitrary tap on an obscured coordinate, decides when to stop.
        if nx:trace.append(box(nx[0]))
        if reverse:q.adb('shell','input','swipe','524','905','524','1360','480')
        else:q.adb('shell','input','swipe','524','1720','526','1150','395')
        time.sleep(.24)
    idx['inlineFooterAttempts']=trace[-15:];dump();raise AssertionError('Could not expose entire standard gallery footer above navigation')
def seek_scroller_value(label,steps=16):
    for k in range(steps+1):
        t=q.screen(timeout=8)
        if exists(t,label):return t
        ns=[box(n) for n in t.iter('node') if n.get('scrollable')=='true' and box(n)]
        if not ns:raise AssertionError('The normal foreground surface has no scrollable container for '+label)
        # Scroll well inside the actual native menu/sheet instead of behind the menu.
        l,top,r,bt=max(ns,key=lambda b:(b[3]-b[1])*(b[2]-b[0]))
        yy=top+int((bt-top)*.78);yy2=top+int((bt-top)*.30)
        q.adb('shell','input','swipe',str((l+r)//2),str(yy),str((l+r)//2),str(yy2),'370');time.sleep(.2)
    raise AssertionError('No genuine enabled control '+label)
def pick_scroller(label):
    t=seek_scroller_value(label);touch_node(pick(t,label))
def real_saved():
    pr();pick_scroller('Saved messages')
    save(39,'Saved chat messages library',anyguard('0 saved messages','No cached saved messages. Connect to refresh your library.','Long-press a message in any chat and choose Save message.','Could not refresh · Retry'))
def new_chat():
    menu();tap('New chat')
    save(43,'New chat recipient selector','New chat','Close New chat','Direct message','Channel','Mira Sen')
def via_settings():
    pr();tap('Settings');wait('Settings','Appearance')
def setting_root():
    via_settings();save(47,'App settings overview','Settings','Appearance',anyguard('Privacy & Security','Notifications','Account'))
def appearance_checked():
    via_settings();pick_scroller('Appearance')
    save(48,'App appearance options','Appearance',anyguard('App appearance','Light / dark','Dark','Light'))
def notifications_checked():
    via_settings();pick_scroller('Notifications')
    save(49,'Notifications settings','Notifications',anyguard('Message previews','Incoming sound','Notification tone'))
def privacy_checked():
    via_settings();pick_scroller('Privacy & Security')
    save(50,'Privacy and security settings, no switch changed','Privacy & Security',anyguard('Read receipts','Private account'))
def real_stamp_pack():
    chats();tap('Open chat with Nico Vale');wait('Sticker: Paw','Open message tools');tap('Open message tools');wait('Attachments','Close attachments')
    for _ in range(70):
        t=q.screen(timeout=8)
        if exists(t,'Sticker'):
            n=pick(t,'Sticker');b=box(n)
            if b[3]-b[1]>=30 and b[1]>1300 and b[3]<2175:
                touch_node(n);break
        xs=[box(n) for n in t.iter('node') if n.get('scrollable')=='true' and box(n)]
        tray=next((v for v in sorted(xs,key=lambda a:-a[1]) if v[1]>=1100 and v[3]<=2210),None)
        if tray is None:raise AssertionError('Normal attachment tray scrolling region not present')
        l,y,r,b=tray;cx=(l+r)//2;q.adb('shell','input','swipe',str(cx),str(y+(b-y)*77//100),str(cx),str(y+(b-y)*38//100),'450');time.sleep(.18)
    else:raise AssertionError('No fully visible Sticker action in native tray')
    tap('Nature');t=wait('Stamps','Nature')
    title=next((s for n in t.iter('node') for s in labels(n) if s.casefold()=='send paw stamp from nature'),None)
    if not title:title='Send paw stamp from Nature';seek_scroller_value(title)
    save(35,'Native Nature sticker pack with Paw option','Stamps','Nature',title)

if __name__=='__main__':
    idx['device']={k:q.adb('shell','getprop',k).strip() for k in ('ro.product.manufacturer','ro.product.model','ro.build.version.release','ro.build.version.sdk','ro.build.fingerprint','ro.kernel.qemu')};idx['dimensions']=q.adb('shell','wm','size').strip();idx['density']=q.adb('shell','wm','density').strip()
    idx['fixture']='Supplement only: same signed synthetic owner profile; own note appears first in For You ranking. Following, profiles, chats and all UI logic unchanged. No publication.';dump()
    jobs=[(67,'Owner review',own_initial),(13,'Clear fully usable gallery footer; inline second photo and return',clear_gallery_footer),(43,'New-chat recipients',new_chat),(39,'Saved message library',real_saved),(47,'Settings via profile',setting_root),(48,'Appearance',appearance_checked),(49,'Notification preferences',notifications_checked),(50,'Privacy and security',privacy_checked),(35,'Native Nature pack in attachment grid',real_stamp_pack)]
    try:
        q.prepare_fresh_home()
        for i,k,fn in jobs:rooted(i,k,fn)
        idx['complete']=all(idx['routes'].get(k)=='completed' for _,k,_ in jobs)
    except Exception as e:idx['complete']=False;idx['entryFailure']=repr(e)[:600]
    finally:dump();print(json.dumps(idx,indent=2),flush=True)

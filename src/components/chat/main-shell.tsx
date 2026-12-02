// Pulse Chat - main shell: four-tab layout inside the phone
// frame with ChatRoom rendered as a full-screen overlay, plus
// the system chrome: a glass command bar (Spotlight search ⌘K /
// Ctrl+K + Settings), edge-swipe tab switching, the liquid-glass
// floating dock (acrylic style) and the Spotlight / Settings
// overlays.
'use client'

import { useCallback, useEffect, useRef, useState, useSyncExternalStore } from 'react'
import { AnimatePresence, motion, useReducedMotion, type Variants } from 'framer-motion'
import { useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { haptic } from '@/lib/pulse-settings'
import type { AppUser } from '@/lib/types'
import { apiJson } from '@/lib/pulse-utils'
import { usePrefs } from '@/lib/prefs'
import { ease } from '@/lib/motion'
import { navigateHash, subscribeHash } from '@/lib/hash-router'
import { useUiTheme } from '@/lib/ui-theme'
import {
  PulseNavBar,
  zoneFor,
  useNavStyle,
  type PulseTab,
  type NavContextAction,
} from '@/components/chat/nav-router'
import { ChatsTab } from '@/components/chat/chats-tab'
import { AnuxeveNotifications } from './anuxeve-notifications'
import { ContactsTab } from '@/components/chat/contacts-tab'
import { ProfileTab } from '@/components/chat/profile-tab'
import { HubTab } from '@/components/hub/hub-tab'
import { ChatRoom } from '@/components/chat/chat-room'
import { CallOverlay, useCallSession, type CallPeer } from '@/components/chat/call-overlay'
import { GroupCallOverlay, GroupCallRingBanner, useGroupCallSession } from '@/components/chat/group-call-overlay'
import type { CallKind } from '@/lib/call-types'
import { PipChat } from '@/components/chat/pip-chat'
import { NewChatSheet } from '@/components/chat/new-chat-sheet'
import { JoinGroupSheet } from '@/components/chat/join-sheet'
import { SettingsScreen } from '@/components/chat/settings-screen'
import { SpotlightOverlay } from '@/components/chat/spotlight'
import { useReminderDueLoop } from '@/components/chat/reminders-sheet'

const TAB_LABEL: Record<PulseTab, string> = {
  chats: 'Home',
  hub: 'Hub',
  contacts: 'Explore',
  notifications: 'Notifications',
  profile: 'Profile',
}

/** Canonical tab order - drives auto direction for slide/fade transitions. */
const TAB_ORDER: Array<PulseTab> = ['chats', 'contacts', 'notifications', 'profile', 'hub']

/** Deep links that live INSIDE a tab → owning tab (R27 lead).
 *  R34-a: #/calls is a chats-tab sub-page like #/chats/archived.
 *  R35-b: #/mentions joins them (Discord mobile 'Mentions' pattern). */
const TAB_BOOSTS: Array<[prefix: string, tab: PulseTab]> = [
  ['#/contacts', 'contacts'],
  ['#/hub', 'hub'],
  ['#/chats', 'chats'],
  ['#/calls', 'chats'],
  ['#/mentions', 'chats'],
]

/** Initial tab for a boot deep link (SSR-safe; overlays like #/settings stay on chats). */
function bootTabFromHash(): PulseTab {
  if (typeof window === 'undefined') return 'chats'
  const hash = window.location.hash
  const hit = TAB_BOOSTS.find(([prefix]) => hash.startsWith(prefix))
  return hit ? hit[1] : 'chats'
}

/**
 * Direction-aware tab-panel transition (R22): content slides ±24px +
 * fades with the signature swift-out ease. popLayout lets the outgoing
 * panel fly while the incoming one settles. Reduced motion → instant swap.
 */
function makePanelVariants(reduced: boolean): Variants {
  return {
    enter: (dir: number) => (reduced ? { opacity: 0 } : { opacity: 0, x: dir * 24 }),
    center: { opacity: 1, x: 0 },
    exit: (dir: number) => (reduced ? { opacity: 0 } : { opacity: 0, x: dir * -24 }),
  }
}

export function MainShell({ me }: { me: AppUser }) {
  // tab + last travel direction kept together so AnimatePresence always
  // knows which way to slide (dock taps: index order · swipes: gesture).
  // Initial tab derives from the boot hash - a deep link like #/contacts/add
  // or #/hub/... opens its owning tab from the very first render (R27 lead).
  const [navState, setNavState] = useState<{ tab: PulseTab; dir: 1 | -1 }>(() => ({
    tab: bootTabFromHash(),
    dir: 1,
  }))
  const tab = navState.tab
  const changeTab = useCallback((next: PulseTab, dir?: 1 | -1) => {
    setNavState((prev) => {
      if (prev.tab === next) return prev
      const nextDir: 1 | -1 = dir ?? (TAB_ORDER.indexOf(next) > TAB_ORDER.indexOf(prev.tab) ? 1 : -1)
      return { tab: next, dir: nextDir }
    })
  }, [])
  const [navStyle] = useNavStyle()
  const navZone = zoneFor(navStyle)
  const [uiTheme] = useUiTheme()
  const [openConversationId, setOpenConversationId] = useState<string | null>(() => {
    // R9 - push tap-through: a notificationclick that found NO live Pulse tab
    // opens a fresh window on /?conversation=<id> (sw-push.js). Lifting the
    // param straight into the initial open-room state means the room mounts
    // with the shell - no setState-in-effect anywhere on this path.
    if (typeof window === 'undefined') return null
    const deepLink = new URLSearchParams(window.location.search).get('conversation')?.trim() ?? ''
    return deepLink.length > 0 && deepLink.length <= 64 ? deepLink : null
  })
  /** frozen pre-open read watermark for the open conversation (unread divider) */
  const [openConversationAnchorMs, setOpenConversationAnchorMs] = useState<number | null>(null)
  /** message to scroll-to + flash once the room's history is rendered (global-search hit) */
  const [jumpMessageId, setJumpMessageId] = useState<string | null>(null)
  const [newChatOpen, setNewChatOpen] = useState(false)
  const [newChatMode, setNewChatMode] = useState<'dm' | 'group' | 'channel'>('dm')
  // generation bumps per open-session so the sheet remounts with fresh state;
  // sheetMounted keeps it rendered through the vaul close animation
  const [newChatGeneration, setNewChatGeneration] = useState(0)
  const [sheetMounted, setSheetMounted] = useState(false)
  // system overlays - Spotlight search palette + full-screen Settings tree.
  // Deep-link boot: the hash is read through a snapshot subscription (no
  // setState-in-effect) so #/settings… opens settings on ANY mount order;
  // closing settings clears the hash (SettingsScreen.closeAll → navigate('/')),
  // which flips the snapshot back - one source of truth, zero effects.
  const [spotlightOpen, setSpotlightOpen] = useState(false)
  const [settingsOpen, setSettingsOpen] = useState(false)
  const settingsDeepLink = useSyncExternalStore(
    subscribeHash,
    () => typeof window !== 'undefined' && window.location.hash.startsWith('#/settings'),
    () => false,
  )
  const settingsVisible = settingsOpen || settingsDeepLink

  // R27 lead: deep-link tab boost (live) 
  // Hash changes landing on a tab-owned route (#/contacts/*, #/hub/*,
  // #/chats/*) activate that tab while no room overlay owns the screen.
  // setState runs inside the subscription callback (an external event),
  // never synchronously in the effect body.
  const openConversationRef = useRef<string | null>(null)
  useEffect(() => {
    openConversationRef.current = openConversationId
  }, [openConversationId])
  useEffect(() => {
    const unsub = subscribeHash(() => {
      if (openConversationRef.current !== null) return
      const hash = typeof window !== 'undefined' ? window.location.hash : ''
      const hit = TAB_BOOSTS.find(([prefix]) => hash.startsWith(prefix))
      if (hit) setNavState((s) => (s.tab === hit[1] ? s : { tab: hit[1], dir: 1 }))
    })
    return unsub
  }, [])
  // end deep-link tab boost 
  const queryClient = useQueryClient()
  const hydratePrefs = usePrefs((s) => s.hydrate)
  const reducedMotion = useReducedMotion()
  const panelVariants = makePanelVariants(reducedMotion === true)
  // edge-swipe intent anchor: only touches born within 24px of a screen
  // edge can become tab switches (never hijacks vertical scroll)
  const swipeAnchor = useRef<{ x: number; y: number; edge: 'left' | 'right' } | null>(null)
  /** invite deep-link code lifted from ?join= (null = none pending) */
  const [pendingInviteCode, setPendingInviteCode] = useState<string | null>(() => {
    // pure read - consumed on first render, cleaned up just after mount
    if (typeof window === 'undefined') return null
    const code = new URLSearchParams(window.location.search).get('join')?.trim().toUpperCase() ?? ''
    return code.length > 0 ? code.slice(0, 16) : null
  })
  // R9 - push tap-through (focused-tab path): notificationclick focuses THIS
  // tab and posts { type:'pulse:open-conversation', conversationId } - route
  // it into the same open-room flow from inside the event callback (never
  // the effect body). No service worker controlling the page → no-op.
  useEffect(() => {
    if (typeof navigator === 'undefined' || !('serviceWorker' in navigator)) return
    const onSwPushTap = (event: MessageEvent) => {
      const data = event.data as { type?: string; conversationId?: unknown } | null
      if (data?.type !== 'pulse:open-conversation') return
      const id = typeof data.conversationId === 'string' ? data.conversationId.trim() : ''
      if (id.length === 0 || id.length > 64) return
      setOpenConversationAnchorMs(null)
      setJumpMessageId(null)
      setOpenConversationId(id)
    }
    navigator.serviceWorker.addEventListener('message', onSwPushTap)
    return () => navigator.serviceWorker.removeEventListener('message', onSwPushTap)
  }, [])

  // R9 - strip ?conversation= once captured into open-room state (mount-only
  // history edit, no setState - a refresh after this never re-opens the room)
  useEffect(() => {
    const params = new URLSearchParams(window.location.search)
    if (!params.has('conversation')) return
    params.delete('conversation')
    const rest = params.toString()
    window.history.replaceState(null, '', window.location.pathname + (rest ? `?${rest}` : ''))
  }, [])

  // strip ?join= from the URL once the sheet is up (history-only side
  // effect - no setState here, so refresh never re-prompts)
  useEffect(() => {
    if (pendingInviteCode === null) return
    const params = new URLSearchParams(window.location.search)
    if (!params.has('join')) return
    params.delete('join')
    const rest = params.toString()
    window.history.replaceState(null, '', window.location.pathname + (rest ? `?${rest}` : ''))
  }, [pendingInviteCode])

  // pull server-truth preferences once per session (real /api/settings)
  useEffect(() => {
    void hydratePrefs(me.id)
  }, [hydratePrefs, me.id])

  // R33-b - shell-level reminder due loop: nudges fire on EVERY tab while no
  // room is open. The hook is a module-level singleton (owner flag), so this
  // mount and the per-room mounts in chat-room never double-poll or
  // double-toast - whichever mounts first owns the single 30s poll timer.
  useReminderDueLoop(me.id)

  // R35-b: shell-level calls (closes the R33-a honest gap) 
  // ONE useCallSession + ONE <CallOverlay> live HERE, above every tab and
  // overlay, so an incoming ring surfaces anywhere - Chats tab included -
  // not only while the DM room is open. The open room asks the shell to
  // dial through onStartCall: the request commits as `callTarget`, the
  // hook's internal refs sync it (peer + conversation), and the effect
  // below fires the outgoing ring exactly once per request. The target
  // deliberately STAYS set while the call lives - the hook reads it for
  // ICE relay for the call's whole duration - and it is invisible/harmless
  // afterwards (the overlay only renders while state !== 'idle', and the
  // next dial always overwrites it).
  const [callTarget, setCallTarget] = useState<{
    conversationId: string
    peer: CallPeer
    kind: CallKind
  } | null>(null)
  const dialedTargetRef = useRef<object | null>(null)
  const callSession = useCallSession({
    meId: me.id,
    meName: me.name,
    meColor: me.color,
    meAvatar: me.avatar,
    conversationId: callTarget?.conversationId ?? openConversationId ?? '',
    peer: callTarget?.peer ?? null,
  })
  useEffect(() => {
    if (callTarget === null) return
    if (dialedTargetRef.current === callTarget) return // one dial per request
    dialedTargetRef.current = callTarget
    if (callSession.state === 'idle') {
      callSession.startCall(callTarget.kind)
    } else {
      // Defensive: the full-screen overlay blocks taps while a call is live,
      // so this branch is practically unreachable.
      toast.error('Finish the current call first')
    }
  }, [callTarget, callSession.state, callSession.startCall])

  //  Group calls (mesh): the SAME shell-level contract - one session + one
  // overlay, rings surface anywhere, the open group room dials through
  // onStartGroupCall. joinOngoing/joinCall never re-ring (ring already sent).
  const [groupCallTarget, setGroupCallTarget] = useState<{
    conversationId: string
    kind: CallKind
    title: string
  } | null>(null)
  const groupDialedRef = useRef<object | null>(null)
  const [groupCallTitle, setGroupCallTitle] = useState('')
  const groupSession = useGroupCallSession({
    meId: me.id,
    meName: me.name,
    meColor: me.color,
    meAvatar: me.avatar,
    conversationId: openConversationId ?? '',
    enabled: true,
  })
  // Dial handler: event-time state (title), then the dial effect fires the ring.
  const handleGroupDial = useCallback(
    (call: { conversationId: string; kind: CallKind; title: string }) => {
      setGroupCallTitle(call.title)
      setGroupCallTarget(call)
    },
    [],
  )
  useEffect(() => {
    if (groupCallTarget === null) return
    if (groupDialedRef.current === groupCallTarget) return // one dial per request
    groupDialedRef.current = groupCallTarget
    if (groupSession.state === 'idle' && callSession.state === 'idle') {
      groupSession.startCall(groupCallTarget.kind)
    } else {
      toast.error('Finish the current call first')
    }
  }, [groupCallTarget, groupSession.state, groupSession.startCall, callSession.state])

  // ⌘K / Ctrl+K toggles Spotlight from anywhere in the shell
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && !e.altKey && !e.shiftKey && e.key.toLowerCase() === 'k') {
        e.preventDefault()
        setSettingsOpen(false)
        setSpotlightOpen((v) => !v)
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  const openNewChat = (mode: 'dm' | 'group' | 'channel') => {
    setNewChatMode(mode)
    setNewChatGeneration((g) => g + 1)
    setSheetMounted(true)
    // render the fresh sheet closed for a frame so vaul plays its slide-up
    setNewChatOpen(false)
    setTimeout(() => setNewChatOpen(true), 30)
  }

  /** contextual-dock chip + R26-e overflow menu - per-tab actions wired to the same flows as the shell */
  const handleContextAction = useCallback((action: NavContextAction) => {
    if (action === 'new-chat') openNewChat('dm')
    else if (action === 'new-group') openNewChat('group')
    else if (action === 'search') setSpotlightOpen(true)
    else if (action === 'saved') changeTab('profile') // Saved library lives in the profile tab
    else if (action === 'stories') changeTab('chats') // Stories rail lives atop the chats tab
    else setSettingsOpen(true)
  }, [changeTab])

  const handleSheetClose = (next: boolean) => {
    setNewChatOpen(next)
    if (!next) {
      setTimeout(() => setSheetMounted(false), 300)
    }
  }

  // edge-swipe tab switching (R22) 
  // left edge + swipe right → previous tab · right edge + swipe left → next.
  // Pure passive listeners: no preventDefault, so vertical scroll and inner
  // carousels are never hijacked; intent cancels the moment it turns vertical.
  const onContentTouchStart = (e: React.TouchEvent) => {
    if (reducedMotion) return
    if (openConversationId !== null || settingsVisible || spotlightOpen) return
    const t = e.touches[0]
    if (!t) return
    const edge: 'left' | 'right' | null =
      t.clientX <= 24 ? 'left' : t.clientX >= window.innerWidth - 24 ? 'right' : null
    swipeAnchor.current = edge ? { x: t.clientX, y: t.clientY, edge } : null
  }

  const onContentTouchMove = (e: React.TouchEvent) => {
    const anchor = swipeAnchor.current
    if (!anchor) return
    const t = e.touches[0]
    if (!t) return
    if (Math.abs(t.clientY - anchor.y) > Math.abs(t.clientX - anchor.x) + 8) {
      swipeAnchor.current = null // vertical intent - release the gesture
    }
  }

  const onContentTouchEnd = (e: React.TouchEvent) => {
    const anchor = swipeAnchor.current
    swipeAnchor.current = null
    if (!anchor || reducedMotion) return
    const t = e.changedTouches[0]
    if (!t) return
    const dx = t.clientX - anchor.x
    if (Math.abs(dx) < 56) return // too short - a tap, not a swipe
    const idx = TAB_ORDER.indexOf(tab)
    if (anchor.edge === 'left' && dx > 0 && idx > 0) {
      haptic(8)
      changeTab(TAB_ORDER[idx - 1], -1)
    } else if (anchor.edge === 'right' && dx < 0 && idx < TAB_ORDER.length - 1) {
      haptic(8)
      changeTab(TAB_ORDER[idx + 1], 1)
    }
  }

  /** Spotlight → People row: open (or lazily create) a 1:1 DM, same call as NewChatSheet. */
  const openDmByUserId = useCallback(
    async (userId: string) => {
      try {
        const res = await apiJson<{ conversation: { id: string } }>('/api/conversations', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ creatorId: me.id, memberIds: [userId], isGroup: false }),
        })
        void queryClient.invalidateQueries({ queryKey: ['conversations', me.id] })
        setOpenConversationAnchorMs(null)
        setJumpMessageId(null)
        setOpenConversationId(res.conversation.id)
      } catch (err) {
        toast.error(err instanceof Error ? err.message : 'Could not open that chat')
      }
    },
    [me.id, queryClient],
  )

  return (
    <div data-ui={`ui-${uiTheme}`} className="ui-root relative flex h-full flex-col overflow-hidden">
      {/* R26: the old top capsule (label + Search + Settings) is REMOVED by design -
          settings + search live in the nav system and hash sub-pages now. */}

      <div className="flex min-h-0 flex-1">
        {navZone === 'side' && !settingsVisible ? (
          <PulseNavBar
            me={me}
            active={tab}
            onChange={changeTab}
            onSearch={() => setSpotlightOpen(true)}
            onSettings={() => setSettingsOpen(true)}
            onContextAction={handleContextAction}
          />
        ) : null}
        <div
          className="relative min-h-0 flex-1"
          onTouchStart={onContentTouchStart}
          onTouchMove={onContentTouchMove}
          onTouchEnd={onContentTouchEnd}
          onTouchCancel={() => {
            swipeAnchor.current = null
          }}
        >
        {/* sync crossfade: both panels are absolute inset-0 already, so the
            outgoing and incoming overlap for 220ms (slide+fade swap).
            (popLayout stalled the enter tween at its first keyframe here.) */}
        <AnimatePresence initial={false} custom={navState.dir}>
          <motion.div
            key={tab}
            role="tabpanel"
            aria-label={`${TAB_LABEL[tab]} tab`}
            custom={navState.dir}
            variants={panelVariants}
            initial="enter"
            animate="center"
            exit="exit"
            transition={{ duration: reducedMotion ? 0 : 0.22, ease: ease.out }}
            className="absolute inset-0 z-[1]"
            style={reducedMotion ? undefined : { willChange: 'transform' }}
          >
            {tab === 'chats' ? (
              <ChatsTab
                me={me}
                onOpenConversation={(conversationId, anchorMs, jumpTargetId) => {
                  setOpenConversationAnchorMs(anchorMs)
                  setJumpMessageId(jumpTargetId ?? null)
                  setOpenConversationId(conversationId)
                }}
                onOpenContacts={() => changeTab('contacts')}
                onRequestNewChat={() => openNewChat('dm')}
                onGoProfile={() => changeTab('profile')}
              />
            ) : null}
            {tab === 'hub' ? (
              <HubTab
                me={me}
                onOpenConversation={(conversationId) => {
                  setOpenConversationAnchorMs(null)
                  setJumpMessageId(null)
                  setOpenConversationId(conversationId)
                }}
              />
            ) : null}
            {tab === 'contacts' ? (
              <ContactsTab
                me={me}
                onOpenConversation={(conversationId) => {
                  setOpenConversationAnchorMs(null)
                  setJumpMessageId(null)
                  setOpenConversationId(conversationId)
                }}
                onGoProfile={() => changeTab('profile')}
                onRequestNewGroup={() => openNewChat('group')}
              />
            ) : null}
            {tab === 'notifications' ? <AnuxeveNotifications key={me.id} me={me} onOpenConversation={conversationId=>{
              setOpenConversationAnchorMs(null);setJumpMessageId(null);setOpenConversationId(conversationId)
            }}/> : null}
            {tab === 'profile' ? (
              <ProfileTab
                me={me}
                onOpenSavedMessage={(conversationId, messageId) => {
                  changeTab('chats')
                  setOpenConversationAnchorMs(null)
                  setJumpMessageId(messageId)
                  setOpenConversationId(conversationId)
                }}
                onOpenHub={() => changeTab('hub')}
                onOpenSettings={() => setSettingsOpen(true)}
              />
            ) : null}
          </motion.div>
        </AnimatePresence>

        <AnimatePresence>
          {openConversationId !== null ? (
            <ChatRoom
              key="chat-room"
              me={me}
              conversationId={openConversationId}
              unreadAnchorMs={openConversationAnchorMs}
              initialJumpMessageId={jumpMessageId}
              onStartCall={setCallTarget}
              onStartGroupCall={handleGroupDial}
              onClose={() => setOpenConversationId(null)}
            />
          ) : null}
        </AnimatePresence>
        </div>
      </div>

      {/* R28 lead: shell-level floating panes - visible over the tabs while no
          room owns the screen (the room mounts its own instance inside its
          overlay, so the two never co-render). Pointer-transparent wrapper. */}
      {openConversationId === null && !settingsVisible ? <PipChat me={me} /> : null}

      {/* R25 nav system - 12 architectures, one mount point. Bottom/top/overlay
          zones float here; the side rail renders in the flex row above. Hidden
          while a chat room, Settings or a blocking sheet owns the screen. */}
      <AnimatePresence>
        {openConversationId === null && navZone !== 'side' && !settingsVisible && !sheetMounted && pendingInviteCode === null ? (
          <PulseNavBar
            key={`nav-${navStyle}`}
            me={me}
            active={tab}
            onChange={changeTab}
            onSearch={() => setSpotlightOpen(true)}
            onSettings={() => setSettingsOpen(true)}
            onContextAction={handleContextAction}
          />
        ) : null}
      </AnimatePresence>

      {sheetMounted ? (
        <NewChatSheet
          key={newChatGeneration}
          me={me}
          open={newChatOpen}
          onOpenChange={handleSheetClose}
          initialMode={newChatMode}
          onConversationOpened={(conversationId) => {
            setNewChatOpen(false)
            setOpenConversationAnchorMs(null)
            setJumpMessageId(null)
            setOpenConversationId(conversationId)
          }}
        />
      ) : null}

      {pendingInviteCode !== null ? (
        <JoinGroupSheet
          me={me}
          code={pendingInviteCode}
          open
          onClose={() => setPendingInviteCode(null)}
          onJoined={(conversationId) => {
            setPendingInviteCode(null)
            setOpenConversationAnchorMs(null)
            setJumpMessageId(null)
            setOpenConversationId(conversationId)
          }}
        />
      ) : null}

      {/* Settings - full-screen tree (z-70, above tab content; dock hidden while open) */}
      <AnimatePresence>
        {settingsVisible ? (
          <SettingsScreen
            open
            onClose={() => {
              setSettingsOpen(false)
              // clear a deep-link hash so the boot snapshot releases (any close path)
              if (typeof window !== 'undefined' && window.location.hash.startsWith('#/settings')) {
                navigateHash('/')
              }
            }}
            me={me}
            onOpenHub={() => {
              setSettingsOpen(false)
              changeTab('hub')
            }}
          />
        ) : null}
      </AnimatePresence>

      {/* R35-b - the SINGLE app-wide call overlay (fixed inset-0 z-80):
          rises over tabs, rooms, sheets and the dock; incoming rings
          surface on any screen, outgoing dials come from the room's
          header buttons through onStartCall above. */}
      <CallOverlay session={callSession} />

      {/* Group calls - ring/ongoing banner floats above content, the mesh
          overlay is the SINGLE app-wide group call surface (z-95). */}
      <div className="pointer-events-none fixed inset-x-0 bottom-24 z-[85] flex justify-center px-2">
        <div className="pointer-events-auto w-full max-w-md">
          <GroupCallRingBanner session={groupSession} />
        </div>
      </div>
      <GroupCallOverlay
        session={groupSession}
        title={groupSession.ring?.title || groupCallTitle || 'Group call'}
        me={{ name: me.name, color: me.color, avatar: me.avatar }}
      />

      {/* Spotlight - global search palette (z-90, above everything incl. the dock) */}
      <AnimatePresence>
        {spotlightOpen ? (
          <SpotlightOverlay
            open
            onClose={() => setSpotlightOpen(false)}
            onOpenConversation={(conversationId, anchorMs, jumpTargetId) => {
              setSpotlightOpen(false)
              setOpenConversationAnchorMs(anchorMs ?? null)
              setJumpMessageId(jumpTargetId ?? null)
              setOpenConversationId(conversationId)
            }}
            onOpenDm={(userId) => void openDmByUserId(userId)}
            onRequestNewChat={() => openNewChat('dm')}
            onOpenHub={() => changeTab('hub')}
          />
        ) : null}
      </AnimatePresence>
    </div>
  )
}

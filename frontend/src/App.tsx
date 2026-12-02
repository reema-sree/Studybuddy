import { useState } from 'react'
import {
  BookOpen, CalendarDays, ChevronRight, Compass, Flame, Gamepad2,
  Gem, GraduationCap, Hammer, Home, Leaf, MessageCircle, Plus,
  Search, Settings, ShieldCheck, Sparkles, Swords, Users, Video,
  Volume2, X,
} from 'lucide-react'

type Room = { title: string; subject: string; people: number; level: string; color: string; icon: string }

const rooms: Room[] = [
  { title: 'Redstone Lab', subject: 'Computer Science', people: 2, level: 'Focused', color: 'mint', icon: '⚙️' },
  { title: 'Enchanted Library', subject: 'Mathematics', people: 3, level: 'Study party', color: 'violet', icon: '📚' },
  { title: 'The Oak Study', subject: 'Physics', people: 1, level: 'Quiet room', color: 'peach', icon: '🌳' },
]

const nav = [
  { label: 'My world', icon: Home },
  { label: 'Study rooms', icon: Users },
  { label: 'My quests', icon: Swords },
  { label: 'Notebook', icon: BookOpen },
  { label: 'AI companion', icon: Sparkles },
]

export default function App() {
  const [active, setActive] = useState('My world')
  const [showCreate, setShowCreate] = useState(false)
  const [roomName, setRoomName] = useState('')

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <a className="brand" href="#" aria-label="StudyBuddy home">
          <span className="brand-cube"><Gamepad2 size={22} /></span>
          <span>study<span className="brand-highlight">buddy</span><small>YOUR LITTLE STUDY WORLD</small></span>
        </a>
        <div className="world-label"><span className="online-dot" /> YOUR WORLD</div>
        <nav className="main-nav" aria-label="Main navigation">
          {nav.map(({ label, icon: Icon }) => (
            <button key={label} className={active === label ? 'nav-item active' : 'nav-item'} onClick={() => setActive(label)}>
              <Icon size={18} /><span>{label}</span>{label === 'AI companion' && <span className="nav-new">NEW</span>}
            </button>
          ))}
        </nav>
        <div className="sidebar-divider" />
        <div className="world-label">YOUR PROGRESS</div>
        <div className="level-card">
          <div className="level-top"><span className="level-icon">⚒</span><span>LEVEL 08</span><span className="level-xp">720 XP</span></div>
          <div className="xp-track"><span /></div>
          <small>280 XP to next level</small>
        </div>
        <div className="sidebar-bottom">
          <div className="friend-stack"><span>🧑🏽‍💻</span><span>👩🏻‍🎨</span><span>🧑🏼‍🔬</span><b>+4</b></div>
          <p><strong>Your study crew</strong><small>4 buddies online</small></p>
          <button className="icon-button" aria-label="Open messages"><MessageCircle size={17} /></button>
          <button className="icon-button" aria-label="Settings"><Settings size={17} /></button>
        </div>
      </aside>

      <section className="main-area">
        <header className="topbar">
          <div className="breadcrumb"><span>MY WORLD</span><ChevronRight size={14} /><strong>{active.toUpperCase()}</strong></div>
          <div className="top-actions"><div className="streak"><Flame size={17} fill="currentColor" /> 5 day streak</div><button className="avatar-button" aria-label="Profile">🧑🏽‍💻</button></div>
        </header>

        <div className="content">
          <section className="welcome-row">
            <div><div className="eyebrow"><Sparkles size={14} /> TUESDAY, YOUR NEXT LEVEL AWAITS</div><h1>Hey, adventurer! <span>✦</span></h1><p>Your world is growing. Ready to make today count?</p></div>
            <div className="weather-chip"><span>🌤️</span><div><strong>Good study weather</strong><small>Your focus zone is ready</small></div></div>
          </section>

          <section className="hero-panel">
            <div className="hero-copy"><div className="quest-tag"><Gem size={13} /> DAILY QUEST</div><h2>Small steps.<br /><em>Big discoveries.</em></h2><p>Complete a focus session and earn your next XP boost. Your next achievement is closer than you think.</p><button className="primary-button" onClick={() => setActive('My quests')}>View your quests <ChevronRight size={16} /></button></div>
            <div className="hero-world" aria-hidden="true"><div className="sun-pixel" /><div className="cloud cloud-one" /><div className="cloud cloud-two" /><div className="mountain mountain-back" /><div className="mountain mountain-front" /><div className="tree tree-one">🌲</div><div className="tree tree-two">🌳</div><div className="hero-chest">🧰</div><div className="hero-spark">✦</div></div>
          </section>

          <section className="stats-grid" aria-label="Study statistics">
            <article className="stat-card"><span className="stat-icon green"><ClockIcon /></span><div><small>FOCUS TIME</small><strong>2h 40m</strong><em>+35 min this week</em></div></article>
            <article className="stat-card"><span className="stat-icon purple"><BookOpen size={20} /></span><div><small>SESSIONS</small><strong>12</strong><em>3 more than last week</em></div></article>
            <article className="stat-card"><span className="stat-icon orange"><Flame size={20} /></span><div><small>DAY STREAK</small><strong>5 days</strong><em>You're on a roll!</em></div></article>
            <article className="stat-card"><span className="stat-icon pink"><Gem size={20} /></span><div><small>XP EARNED</small><strong>720 XP</strong><em>Level 8 adventurer</em></div></article>
          </section>

          <section className="rooms-section">
            <div className="section-heading"><div><div className="eyebrow"><Compass size={13} /> FIND YOUR PEOPLE</div><h3>Open study rooms</h3><p>Good company makes the grind feel lighter.</p></div><button className="outline-button" onClick={() => setShowCreate(true)}><Plus size={16} /> Create a room</button></div>
            <div className="room-grid">{rooms.map(room => <article className="room-card" key={room.title}><div className={'room-art '+room.color}><span>{room.icon}</span><i>{room.level}</i></div><div className="room-info"><small>{room.subject}</small><h4>{room.title}</h4><div className="room-meta"><span><Users size={14} /> {room.people}/4 adventurers</span><button aria-label={'Preview '+room.title}>Join <ChevronRight size={14} /></button></div></div></article>)}</div>
          </section>
          <footer className="footer-note"><ShieldCheck size={14} /> Your study world is a safe space to learn, grow, and help each other.</footer>
        </div>
      </section>

      {showCreate && <div className="modal-backdrop" role="presentation" onClick={() => setShowCreate(false)}><section className="create-modal" role="dialog" aria-modal="true" aria-labelledby="create-title" onClick={e => e.stopPropagation()}><button className="modal-close" onClick={() => setShowCreate(false)} aria-label="Close"><X size={18} /></button><div className="modal-icon"><Hammer size={22} /></div><div className="eyebrow">BUILD YOUR SPACE</div><h2 id="create-title">Create a study room</h2><p>Give your study corner a name. Room creation will connect to the backend in the next implementation phase.</p><label htmlFor="room-name">ROOM NAME</label><input id="room-name" value={roomName} onChange={e => setRoomName(e.target.value)} placeholder="e.g. The Potion Lab" maxLength={48} /><button className="primary-button full" disabled={!roomName.trim()} onClick={() => setShowCreate(false)}>Save room idea <ChevronRight size={16} /></button></section></div>}
    </main>
  )
}

function ClockIcon() {
  return <CalendarDays size={20} />
}

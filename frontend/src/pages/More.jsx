import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import esewaLogo from '../assets/esewa-logo.png'

export default function More() {
  const navigate = useNavigate()
  const { user, logout } = useAuth()

  const displayName = user?.full_name || 'User'
  const phone = user?.phone_number || ''

  function handleLogout() {
    logout()
    navigate('/login')
  }

  return (
    <div className="flex flex-col min-h-screen min-h-dvh bg-gray-50">

      {/* ── Header ─────────────────────────────── */}
      <header
        className="flex items-center justify-between px-4 pt-10 pb-4"
        style={{ background: 'linear-gradient(145deg, #2D8C3C 0%, #60BB46 100%)' }}
      >
        <div className="flex items-center gap-3">
          {/* Back button */}
          <button
            onClick={() => navigate('/dashboard')}
            className="flex items-center justify-center w-9 h-9 rounded-full cursor-pointer border-none transition-all duration-200 active:scale-90"
            style={{ backgroundColor: 'rgba(255,255,255,0.2)' }}
            aria-label="Go back"
          >
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
              <polyline points="15 18 9 12 15 6" />
            </svg>
          </button>

          {/* Avatar */}
          <div
            className="w-12 h-12 rounded-full flex items-center justify-center flex-shrink-0"
            style={{ backgroundColor: 'rgba(255,255,255,0.25)' }}
          >
            <svg width="28" height="28" viewBox="0 0 24 24" fill="none">
              <path
                d="M12 11.5c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 1.5c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z"
                fill="white"
              />
            </svg>
          </div>
          <div>
            <p className="text-white font-bold text-base leading-tight">{displayName}</p>
            {phone && <p className="text-white/70 text-xs mt-0.5">{phone}</p>}
          </div>
        </div>
        <img src={esewaLogo} alt="eSewa" className="h-7 w-auto object-contain opacity-90" />
      </header>

      {/* ── Content ────────────────────────────── */}
      <div className="flex-1 px-4 py-6 flex flex-col gap-3">

        {/* Logout */}
        <button
          onClick={handleLogout}
          className="w-full flex items-center gap-4 px-4 py-4 rounded-2xl cursor-pointer border-none text-left transition-all duration-150 active:scale-[0.98] hover:opacity-90"
          style={{ backgroundColor: '#fff1f2', border: '1.5px solid #fecdd3' }}
        >
          <div
            className="w-10 h-10 rounded-xl flex items-center justify-center flex-shrink-0"
            style={{ backgroundColor: '#ffe4e6' }}
          >
            <svg
              width="18" height="18" viewBox="0 0 24 24"
              fill="none" stroke="#dc2626" strokeWidth="2"
              strokeLinecap="round" strokeLinejoin="round"
            >
              <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
              <polyline points="16 17 21 12 16 7" />
              <line x1="21" y1="12" x2="9" y2="12" />
            </svg>
          </div>
          <div>
            <p className="text-sm font-semibold" style={{ color: '#dc2626' }}>Logout</p>
            <p className="text-xs mt-0.5" style={{ color: '#f87171' }}>Sign out of your account</p>
          </div>
        </button>

      </div>
    </div>
  )
}

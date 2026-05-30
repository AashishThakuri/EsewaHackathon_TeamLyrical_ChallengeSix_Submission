import { useNavigate } from 'react-router-dom'
import { LoginIcon, PersonPlusIcon } from '../icons/IconSet'
import shieldImg from '../assets/illustraion2.png'

/**
 * AccessCard - "Access your account" card with Login and Create Account buttons
 * Uses the shield-lock illustration image on the right side
 * Matches the eSewa home screen card layout
 */
export default function AccessCard() {
  const navigate = useNavigate()

  return (
    <div
      className="mx-4 sm:mx-5 rounded-2xl p-5 sm:p-6 animate-fade-in-up relative overflow-hidden"
      style={{
        backgroundColor: 'var(--color-card)',
        boxShadow: 'var(--shadow-card)',
        border: '1px solid var(--color-border-light)',
      }}
    >
      <div className="flex items-start justify-between mb-4">
        <div className="flex-1 relative z-10">
          <h2
            className="text-lg font-semibold mb-1"
            style={{ color: 'var(--color-text-dark)' }}
          >
            Access your account
          </h2>
          <p
            className="text-sm leading-relaxed max-w-[70%]"
            style={{ color: 'var(--color-text-muted)' }}
          >
            Login or create a new account
            <br />
            to get started.
          </p>
        </div>

        {/* Shield Lock illustration image - positioned on the right */}
        <div className="absolute right-2 top-[38%] -translate-y-1/2 pointer-events-none">
          <img
            src={shieldImg}
            alt=""
            aria-hidden="true"
            className="w-32 h-32 sm:w-36 sm:h-36 object-contain opacity-90"
          />
        </div>
      </div>

      {/* Action Buttons */}
      <div className="flex gap-3 relative z-10">
        <button
          onClick={() => navigate('/login')}
          className="flex-1 flex items-center justify-center gap-2 py-3 rounded-xl font-semibold text-sm text-white cursor-pointer border-none transition-all duration-200 hover:opacity-90 active:scale-[0.98]"
          style={{ backgroundColor: 'var(--color-esewa-green)' }}
        >
          <LoginIcon size={18} style={{ color: 'white' }} />
          Login
        </button>
        <button
          className="flex-1 flex items-center justify-center gap-2 py-3 rounded-xl font-semibold text-sm cursor-pointer bg-transparent transition-all duration-200 hover:bg-gray-50 active:scale-[0.98]"
          style={{
            color: 'var(--color-text-dark)',
            border: '1.5px solid var(--color-border)',
          }}
        >
          <PersonPlusIcon size={18} style={{ color: 'var(--color-text-dark)' }} />
          Create Account
        </button>
      </div>
    </div>
  )
}

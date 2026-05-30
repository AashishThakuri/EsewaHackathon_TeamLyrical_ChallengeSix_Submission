import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { apiLogin } from '../api/api'
import esewaLogo from '../assets/esewa-logo.png'
import illustration from '../assets/illustration1.png'
import {
  CloseIcon,
  PhoneIcon,
  LockIcon,
  EyeIcon,
  EyeOffIcon,
  EmailIcon,
  FingerprintIcon,
  LoginIcon,
  CheckboxIcon,
  CheckboxCheckedIcon,
  HeadsetIcon,
  ChevronRightIcon,
} from '../icons/IconSet'

/**
 * Login - Login page matching the eSewa login screenshot
 * Features: tab switch (Mobile/Email), MPIN input with eye toggle,
 * remember me, forgot MPIN, fingerprint login, and help card
 */
export default function Login() {
  const navigate = useNavigate()
  const { login } = useAuth()
  const [activeTab, setActiveTab] = useState('mobile')
  const [showPassword, setShowPassword] = useState(false)
  const [rememberMe, setRememberMe] = useState(false)
  const [mobileNumber, setMobileNumber] = useState('')
  const [mpin, setMpin] = useState('')
  const [loading, setLoading] = useState(false)
  const [failedAttempts, setFailedAttempts] = useState(0)
  const [warningToast, setWarningToast] = useState(null)

  useEffect(() => {
    if (!warningToast) return undefined
    const timer = window.setTimeout(() => setWarningToast(null), 1800)
    return () => window.clearTimeout(timer)
  }, [warningToast])

  const showWarning = (message) => {
    setWarningToast({ id: Date.now(), message })
  }

  const handleLogin = async () => {
    if (!mobileNumber.trim() || !mpin.trim()) {
      showWarning('Enter eSewa ID and MPIN/Password.')
      return
    }
    setLoading(true)
    try {
      const data = await apiLogin({
        phone_number: mobileNumber.trim(),
        password: mpin.trim(),
      })
      login(data.access_token, data.user)
      setFailedAttempts(0)
      navigate('/dashboard')
    } catch (err) {
      const nextAttempts = Math.min(failedAttempts + 1, 3)
      setFailedAttempts(nextAttempts)
      const remaining = Math.max(3 - nextAttempts, 0)
      if (nextAttempts >= 3) {
        showWarning('3 incorrect attempts. Redirecting to Forgot MPIN.')
        window.setTimeout(() => navigate('/forgot-mpin'), 1000)
      } else {
        showWarning(`Invalid username or Password. Remaining attempts: ${remaining}`)
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex flex-col min-h-screen min-h-dvh">
      <style>
        {`
          @keyframes login-warning-slide {
            0% { transform: translateY(-110%); opacity: 0; }
            14% { transform: translateY(0); opacity: 1; }
            70% { transform: translateY(0); opacity: 1; }
            100% { transform: translateY(-110%); opacity: 0; }
          }
        `}
      </style>
      {warningToast && (
        <div
          key={warningToast.id}
          className="absolute top-0 left-0 right-0 z-50 px-5 py-4 text-center text-white font-bold text-[15px] leading-snug shadow-lg"
          style={{
            background: 'linear-gradient(135deg, #d45f55 0%, #c9554d 100%)',
            animation: 'login-warning-slide 2.2s cubic-bezier(0.22, 1, 0.36, 1) forwards',
            borderTopLeftRadius: 'inherit',
            borderTopRightRadius: 'inherit',
          }}
        >
          {warningToast.message}
        </div>
      )}
      <div className="flex-1">
        {/* Header */}
        <header className="flex items-center justify-between px-4 sm:px-5 pt-3 pb-2 safe-area-top">
          <div className="flex items-center">
            <img
              src={esewaLogo}
              alt="eSewa"
              className="h-9 sm:h-10 w-auto object-contain -ml-2"
            />
          </div>
          <button
            onClick={() => navigate('/')}
            className="flex items-center justify-center cursor-pointer transition-opacity duration-200 hover:opacity-60 active:scale-90 p-1 -mr-2"
            style={{ 
              backgroundColor: 'transparent',
              border: 'none',
            }}
            aria-label="Close"
          >
            <CloseIcon size={22} style={{ color: '#374151' }} />
          </button>
        </header>

        {/* Welcome Section with Illustration */}
        <section className="relative px-4 sm:px-5 pt-2 pb-4 overflow-hidden" style={{ minHeight: '110px' }}>
          <div className="relative z-10">
            <h1 className="text-2xl sm:text-[1.7rem] font-bold leading-tight mb-1">
              <span style={{ color: 'var(--color-text-dark)' }}>Welcome </span>
              <span style={{ color: 'var(--color-esewa-green)' }}>back</span>
            </h1>
            <p
              className="text-sm sm:text-base leading-relaxed"
              style={{ color: 'var(--color-text-muted)' }}
            >
              Sign in to access your eSewa account
            </p>
          </div>

          {/* Illustration - positioned on the right side */}
          <div
            className="absolute pointer-events-none"
            style={{
              top: '-20px',
              right: '-30px',
              bottom: '-10px',
              width: '65%',
            }}
          >
            <img
              src={illustration}
              alt=""
              aria-hidden="true"
              className="w-full h-full object-cover object-right"
              style={{ objectPosition: '60% center' }}
            />

            {/* White gradient overlay - fades from left */}
            <div
              className="absolute inset-0"
              style={{
                background: 'linear-gradient(to right, #fff 0%, #fff 5%, rgba(255,255,255,0.85) 20%, rgba(255,255,255,0.4) 40%, rgba(255,255,255,0) 60%)',
              }}
            />

            {/* White gradient overlay - fades from bottom */}
            <div
              className="absolute inset-0"
              style={{
                background: 'linear-gradient(to top, #fff 0%, rgba(255,255,255,0.6) 20%, rgba(255,255,255,0) 50%)',
              }}
            />

            {/* White gradient overlay - fades from top */}
            <div
              className="absolute inset-0"
              style={{
                background: 'linear-gradient(to bottom, #fff 0%, rgba(255,255,255,0) 30%)',
              }}
            />
          </div>
        </section>

        {/* Login Form Card */}
        <div
          className="mx-4 sm:mx-5 rounded-2xl p-5 sm:p-6 animate-fade-in-up"
          style={{
            backgroundColor: 'var(--color-card)',
            boxShadow: 'var(--shadow-card)',
            border: '1px solid var(--color-border-light)',
          }}
        >
          {/* Tab Switcher */}
          <div
            className="flex mb-6"
            style={{ borderBottom: '2px solid var(--color-border-light)' }}
          >
            <button
              onClick={() => setActiveTab('mobile')}
              className={`flex-1 pb-3 text-sm font-semibold cursor-pointer bg-transparent border-none transition-colors duration-200 ${
                activeTab === 'mobile' ? '' : ''
              }`}
              style={{
                color:
                  activeTab === 'mobile'
                    ? 'var(--color-esewa-green)'
                    : 'var(--color-text-muted)',
                borderBottom:
                  activeTab === 'mobile'
                    ? '2px solid var(--color-esewa-green)'
                    : '2px solid transparent',
                marginBottom: '-2px',
              }}
            >
              Mobile Number
            </button>
            <button
              onClick={() => setActiveTab('email')}
              className={`flex-1 pb-3 text-sm font-semibold cursor-pointer bg-transparent border-none transition-colors duration-200`}
              style={{
                color:
                  activeTab === 'email'
                    ? 'var(--color-esewa-green)'
                    : 'var(--color-text-muted)',
                borderBottom:
                  activeTab === 'email'
                    ? '2px solid var(--color-esewa-green)'
                    : '2px solid transparent',
                marginBottom: '-2px',
              }}
            >
              Email Address
            </button>
          </div>

          {/* Input Fields */}
          <div className="space-y-4">
            {/* Mobile Number / Email Field */}
            <div>
              <label
                className="block text-sm font-semibold mb-2"
                style={{ color: 'var(--color-text-dark)' }}
              >
                {activeTab === 'mobile'
                  ? 'eSewa ID'
                  : 'Email Address'}
              </label>
              <div
                className="flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-200 focus-within:ring-2 focus-within:ring-[#60BB46]/30 focus-within:border-[#60BB46]"
                style={{
                  backgroundColor: 'var(--color-bg)',
                  border: '1px solid var(--color-border)',
                }}
              >
                {activeTab === 'mobile' ? (
                  <PhoneIcon size={20} style={{ color: 'var(--color-text-light)' }} />
                ) : (
                  <EmailIcon size={20} style={{ color: 'var(--color-text-light)' }} />
                )}
                <input
                  type={activeTab === 'mobile' ? 'tel' : 'email'}
                  placeholder={
                    activeTab === 'mobile'
                      ? 'Mobile number'
                      : 'Enter your email address'
                  }
                  value={mobileNumber}
                  onChange={(e) => setMobileNumber(e.target.value)}
                  className="flex-1 bg-transparent border-none outline-none text-sm"
                  style={{ color: 'var(--color-text-dark)' }}
                />
              </div>
            </div>

            {/* MPIN / Password Field */}
            <div>
              <label
                className="block text-sm font-semibold mb-2"
                style={{ color: 'var(--color-text-dark)' }}
              >
                MPIN / Password
              </label>
              <div
                className="flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-200 focus-within:ring-2 focus-within:ring-[#60BB46]/30 focus-within:border-[#60BB46]"
                style={{
                  backgroundColor: 'var(--color-bg)',
                  border: '1px solid var(--color-border)',
                }}
              >
                <LockIcon size={20} style={{ color: 'var(--color-text-light)' }} />
                <input
                  type={showPassword ? 'text' : 'password'}
                  placeholder="Enter your MPIN or password"
                  value={mpin}
                  onChange={(e) => setMpin(e.target.value)}
                  className="flex-1 bg-transparent border-none outline-none text-sm"
                  style={{ color: 'var(--color-text-dark)' }}
                />
                <button
                  onClick={() => setShowPassword(!showPassword)}
                  className="cursor-pointer bg-transparent border-none p-0 flex items-center"
                  aria-label={showPassword ? 'Hide password' : 'Show password'}
                >
                  {showPassword ? (
                    <EyeOffIcon size={20} style={{ color: 'var(--color-text-light)' }} />
                  ) : (
                    <EyeIcon size={20} style={{ color: 'var(--color-text-light)' }} />
                  )}
                </button>
              </div>
              <p
                className="text-xs mt-1.5"
                style={{ color: 'var(--color-text-muted)' }}
              >
                Enter your MPIN or account password
              </p>
            </div>
          </div>

          {/* Remember me + Forgot MPIN */}
          <div className="flex items-center justify-between mt-4">
            <button
              onClick={() => setRememberMe(!rememberMe)}
              className="flex items-center gap-2 cursor-pointer bg-transparent border-none p-0"
            >
              {rememberMe ? (
                <CheckboxCheckedIcon
                  size={20}
                  style={{ color: 'var(--color-esewa-green)' }}
                />
              ) : (
                <CheckboxIcon size={20} style={{ color: 'var(--color-text-muted)' }} />
              )}
              <span
                className="text-sm"
                style={{ color: 'var(--color-text-dark)' }}
              >
                Remember me
              </span>
            </button>
            <button
              onClick={() => navigate('/forgot-mpin')}
              className="text-sm font-medium cursor-pointer bg-transparent border-none"
              style={{ color: 'var(--color-esewa-green)' }}
            >
              Forgot MPIN?
            </button>
          </div>

          {/* Login Button */}
          <button
            onClick={handleLogin}
            disabled={loading}
            className="w-full flex items-center justify-center gap-2 py-3.5 mt-6 rounded-xl font-semibold text-base text-white cursor-pointer border-none transition-all duration-200 hover:opacity-90 active:scale-[0.98]"
            style={{ backgroundColor: 'var(--color-esewa-green)', opacity: loading ? 0.7 : 1 }}
          >
            {loading ? 'Logging in…' : 'Login'}
            {!loading && <LoginIcon size={20} style={{ color: 'white' }} />}
          </button>

          {/* Divider */}
          <div className="flex items-center gap-3 my-5">
            <div className="flex-1 h-px" style={{ backgroundColor: 'var(--color-border)' }} />
            <span
              className="text-sm"
              style={{ color: 'var(--color-text-muted)' }}
            >
              or
            </span>
            <div className="flex-1 h-px" style={{ backgroundColor: 'var(--color-border)' }} />
          </div>

          {/* Login with Fingerprint */}
          <button
            className="w-full flex items-center justify-center gap-2.5 py-3.5 rounded-xl font-semibold text-sm cursor-pointer bg-transparent transition-all duration-200 hover:bg-gray-50 active:scale-[0.98]"
            style={{
              color: 'var(--color-text-dark)',
              border: '1.5px solid var(--color-border)',
            }}
          >
            <FingerprintIcon size={22} style={{ color: 'var(--color-esewa-green)' }} />
            Login with Fingerprint
          </button>
        </div>

        {/* Help & Support Card */}
        <div
          className="mx-4 sm:mx-5 mt-6 rounded-2xl p-4 sm:p-5 flex items-center gap-3 cursor-pointer transition-all duration-200 hover:shadow-md"
          style={{
            backgroundColor: 'var(--color-card)',
            boxShadow: 'var(--shadow-card)',
            border: '1px solid var(--color-border-light)',
          }}
        >
          <div
            className="w-11 h-11 rounded-full flex items-center justify-center flex-shrink-0"
            style={{ backgroundColor: 'var(--color-esewa-green-light)' }}
          >
            <HeadsetIcon size={22} style={{ color: 'var(--color-esewa-green)' }} />
          </div>
          <div className="flex-1 min-w-0">
            <h3
              className="text-sm font-semibold"
              style={{ color: 'var(--color-text-dark)' }}
            >
              24x7 Help & Support
            </h3>
            <p
              className="text-xs"
              style={{ color: 'var(--color-text-muted)' }}
            >
              We&apos;re here to help anytime
            </p>
          </div>
          <div
            className="w-10 h-10 rounded-full flex items-center justify-center flex-shrink-0"
            style={{
              backgroundColor: 'var(--color-esewa-green-light)',
              border: '1px solid var(--color-esewa-green-lighter)',
            }}
          >
            <ChevronRightIcon size={18} style={{ color: 'var(--color-esewa-green)' }} />
          </div>
        </div>

        {/* Create Account Link */}
        <div className="text-center py-6">
          <p
            className="text-sm"
            style={{ color: 'var(--color-text-muted)' }}
          >
            Don&apos;t have an account?{' '}
            <button
              className="font-semibold cursor-pointer bg-transparent border-none p-0"
              style={{ color: 'var(--color-esewa-green)' }}
            >
              Create Account
            </button>
          </p>
        </div>
      </div>
    </div>
  )
}

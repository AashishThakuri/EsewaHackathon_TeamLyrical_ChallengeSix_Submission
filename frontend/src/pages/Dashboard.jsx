import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { apiDashboard } from '../api/api'
import BottomNav from '../components/BottomNav'
import illustration2 from '../assets/illustration2.png'
import esewaPointsIcon from '../assets/esewa-points.png'
import virtualAssistantImg from '../assets/virtual-assistant.png'
import {
  LoadMoneyIcon,
  SendMoneyIcon,
  BankTransferIcon,
  ScanPayIcon,
  TopupDataIcon,
  ElectricityIcon,
  KhanePaniIcon,
  InternetIcon,
  GovtPaymentIcon,
  TrafficFineIcon,
  RemittanceIcon,
  HealthIcon,
  MoreIcon,
  AirlinesIcon,
  IntlAirlinesIcon,
  SearchIcon,
  NotificationIcon,
  CustomerServiceIcon,
  ChevronRightIcon,
  EyeIcon,
  EyeOffIcon,
} from '../icons/IconSet'

const quickActions = [
  { icon: LoadMoneyIcon, label: 'Load Money' },
  { icon: SendMoneyIcon, label: 'Send Money' },
  { icon: BankTransferIcon, label: 'Bank Transfer' },
]

const forYouItems = [
  { icon: TopupDataIcon, label: 'Topup & Data', sub: 'Saved' },
  { icon: ElectricityIcon, label: 'Electricity', sub: 'Saved' },
  { icon: KhanePaniIcon, label: 'Khanepani', sub: 'Saved' },
  { icon: InternetIcon, label: 'Internet', sub: 'Saved' },
  { icon: AirlinesIcon, label: 'Airlines', sub: 'Saved' },
  { icon: IntlAirlinesIcon, label: 'Intl Airlines', sub: 'Saved' },
]

const moreServices = [
  { icon: GovtPaymentIcon, label: 'Govt. Payment' },
  { icon: TrafficFineIcon, label: 'Traffic Fine' },
  { icon: RemittanceIcon, label: 'Remittance' },
  { icon: HealthIcon, label: 'Health' },
  { icon: MoreIcon, label: 'More' },
]

function getGreeting() {
  const h = new Date().getHours()
  if (h < 12) return 'Good morning'
  if (h < 17) return 'Good afternoon'
  return 'Good evening'
}

function formatBalance(amount) {
  if (!amount && amount !== 0) return '---'
  return `NPR ${Number(amount).toLocaleString('en-IN', { minimumFractionDigits: 2 })}`
}

function formatActivityTime(isoStr) {
  if (!isoStr) return ''
  const d = new Date(isoStr)
  const now = new Date()
  const isToday = d.toDateString() === now.toDateString()
  const time = d.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })
  return isToday ? `Today, ${time}` : d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' }) + `, ${time}`
}

export default function Dashboard() {
  const navigate = useNavigate()
  const { user, logout } = useAuth()
  const [showBalance, setShowBalance] = useState(true)
  const [dashData, setDashData] = useState(null)
  const [loadingDash, setLoadingDash] = useState(true)
  const [dashError, setDashError] = useState('')

  useEffect(() => {
    apiDashboard()
      .then((d) => setDashData(d))
      .catch((err) => {
        if (err.message?.includes('401') || err.message?.toLowerCase().includes('not authenticated')) {
          logout()
          navigate('/login')
        } else {
          setDashError(err.message || 'Failed to load dashboard')
        }
      })
      .finally(() => setLoadingDash(false))
  }, [])

  // Derived values from API
  const displayName = dashData?.user?.full_name?.split(' ')[0] || user?.full_name?.split(' ')[0] || 'User'
  const balance = dashData?.wallet?.balance ?? 0
  const currency = dashData?.wallet?.currency ?? 'NPR'
  const riskLockEnabled = dashData?.security?.risklock_enabled ?? false
  const trustedDevice = dashData?.security?.trusted_device ?? false
  const lastCity = dashData?.security?.last_login_city ?? '—'
  const mpinStatus = dashData?.security?.mpin_status ?? '—'
  const recentActivity = dashData?.recent_activity ?? []

  if (loadingDash) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <p style={{ color: 'var(--color-esewa-green)' }}>Loading dashboard…</p>
      </div>
    )
  }

  return (
    <div className="flex flex-col min-h-screen min-h-dvh">
      <div className="flex-1 pb-24">
        {/* ===== GREEN HEADER AREA ===== */}
        <div className="relative pb-28 pt-4 rounded-b-[3rem]" style={{ background: 'linear-gradient(145deg, #2D8C3C 0%, #60BB46 60%, #60BB46 100%)' }}>
          {/* Illustration Background */}
          <div className="absolute inset-0 z-0 overflow-hidden rounded-b-[3rem] pointer-events-none">
            <img
              src={illustration2}
              alt=""
              aria-hidden="true"
              className="absolute bottom-0 left-0 w-full h-full object-cover object-bottom"
              style={{ opacity: 0.35, mixBlendMode: 'multiply', transform: 'scale(1.15)', transformOrigin: 'bottom' }}
            />
            <div className="absolute inset-0 bg-gradient-to-t from-[#60BB46] via-[#60BB46]/50 to-[#2D8C3C]/70" />
          </div>

          {/* Profile Header */}
          <header className="relative z-10 flex items-center justify-between px-4 sm:px-5 pt-12 pb-2 safe-area-top">
            <div className="flex items-center gap-3.5">
              {/* Avatar */}
              <div className="flex items-center justify-center">
                <svg width="48" height="48" viewBox="0 0 24 24" fill="none" className="opacity-95 drop-shadow-sm">
                  <path d="M12 11.5c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 1.5c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z" fill="white" />
                  <circle cx="19" cy="19" r="4.5" fill="#60BB46" stroke="transparent" />
                  <circle cx="19" cy="19" r="4.5" fill="none" stroke="white" strokeWidth="1" />
                  <polyline points="17.2 19.2 18.4 20.4 20.8 17.6" fill="none" stroke="white" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
                </svg>
              </div>
              {/* Greeting */}
              <div>
                <p className="text-[12px] font-medium text-white/90 mb-0.5">{getGreeting()}</p>
                <h2 className="text-[22px] font-bold text-white leading-none mb-1.5">{displayName}</h2>
                <p className="text-[11px] text-white/80">Ready to pay, send, or scan?</p>
              </div>
            </div>
            {/* Action Buttons */}
            <div className="flex items-center gap-4">
              <button className="flex items-center justify-center cursor-pointer transition-transform duration-200 hover:scale-110 active:scale-95 bg-transparent border-none p-1">
                <SearchIcon size={24} style={{ color: 'white' }} />
              </button>
              <button className="flex items-center justify-center cursor-pointer transition-transform duration-200 hover:scale-110 active:scale-95 bg-transparent border-none p-1 ml-2">
                <div className="relative">
                  <NotificationIcon size={24} style={{ color: 'white' }} />
                  <div className="absolute top-[0px] right-[3px] w-[7px] h-[7px] bg-[#E92E30] rounded-full"></div>
                </div>
              </button>
              <button
                className="flex items-center justify-center cursor-pointer transition-transform duration-200 hover:scale-110 active:scale-95 bg-transparent border-none p-1 relative"
                title="Virtual Assistant"
              >
                <img
                  src={virtualAssistantImg}
                  alt="Virtual Assistant"
                  className="w-[48px] h-[48px] object-contain relative z-10"
                />
              </button>
            </div>
          </header>
        </div>

        {/* ===== UNIFIED WALLET & ACTIONS CARD ===== */}
        <div
          className="mx-4 sm:mx-5 -mt-20 rounded-[1.25rem] relative z-10 bg-white"
          style={{ boxShadow: '0 4px 24px rgba(0,0,0,0.08)' }}
        >
          {/* Top Half: Balance & Points */}
          <div className="flex p-3 pb-1">
            {/* Left side: Balance */}
            <div className="flex-1 pr-1">
              <div
                className="flex items-center gap-1.5 mb-0.5 cursor-pointer w-fit"
                onClick={() => setShowBalance(!showBalance)}
              >
                <span className="text-[11px] font-medium text-gray-500">Wallet balance</span>
                {showBalance ? (
                  <EyeIcon size={14} className="text-gray-400" />
                ) : (
                  <EyeOffIcon size={14} className="text-gray-400" />
                )}
              </div>
              <h2 className="text-[20px] sm:text-[22px] font-bold text-gray-900 leading-tight">
                {showBalance ? formatBalance(balance) : `${currency} ****`}
              </h2>
              <p className="text-[9px] mt-0.5 text-gray-500 flex items-center gap-1">
                Tap to hide <span>|</span> Limits: <span className="text-[#60BB46]">Verified</span>
              </p>
            </div>

            {/* Vertical Divider */}
            <div className="w-[1px] bg-gray-200 mx-2 my-2" />

            {/* Right side: Points */}
            <div className="w-[160px] flex-shrink-0 flex justify-end">
              <div className="group flex items-center gap-2 mb-1 w-full cursor-pointer hover:bg-gray-50 rounded-lg transition-colors p-1">
                <div className="w-16 h-16 flex items-center justify-center flex-shrink-0">
                  <img src={esewaPointsIcon} alt="eSewa Points" className="w-full h-full object-contain" />
                </div>
                <div className="flex-1">
                  <p className="text-[11px] text-gray-500 leading-none mb-1">eSewa Points</p>
                  <p className="text-[15px] font-bold text-gray-900 leading-none">
                    77.37 <span className="text-[10px] font-medium text-[#60BB46] ml-0.5">Redeem</span>
                  </p>
                </div>
                <ChevronRightIcon size={16} className="text-gray-400 group-hover:translate-x-1.5 transition-transform duration-300" />
              </div>
            </div>
          </div>

          {/* Divider with Add Money Button */}
          <div className="relative w-full h-[16px] flex items-center">
            <div className="absolute left-0 right-0 h-[1px] bg-gray-100" />
            <div className="absolute right-4 bg-white pl-2 py-0.5 z-10">
              <button className="flex items-center justify-center gap-1 px-4 py-1.5 rounded-[8px] font-semibold text-[12px] text-white cursor-pointer border-none transition-all duration-200 hover:opacity-90 active:scale-[0.98] bg-[#60BB46] shadow-sm">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.5" strokeLinecap="round">
                  <line x1="12" y1="5" x2="12" y2="19" />
                  <line x1="5" y1="12" x2="19" y2="12" />
                </svg>
                Add Money
              </button>
            </div>
          </div>

          {/* Quick Actions */}
          <div className="flex justify-between divide-x divide-gray-50 px-2 pb-2 pt-0.5">
            {quickActions.map((item, i) => (
              <button
                key={i}
                className="flex-1 flex flex-col items-center justify-center gap-1 py-1 rounded-none cursor-pointer bg-transparent border-none transition-all duration-200 hover:bg-gray-50 active:bg-gray-100"
              >
                <item.icon size={48} />
                <span className="text-[10px] font-medium text-gray-700">{item.label}</span>
              </button>
            ))}
          </div>
        </div>



        {/* ===== RECENT / PENDING ===== */}
        <div
          className="mx-4 sm:mx-5 mt-4 rounded-2xl px-4 py-3 flex items-center gap-3 cursor-pointer transition-all duration-200 hover:shadow-md"
          style={{
            backgroundColor: 'var(--color-card)',
            boxShadow: 'var(--shadow-card)',
            border: '1px solid var(--color-border-light)',
          }}
        >
          <div
            className="w-10 h-10 rounded-xl flex items-center justify-center flex-shrink-0"
            style={{ backgroundColor: 'var(--color-esewa-green-light)' }}
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#60BB46" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
              <rect x="3" y="3" width="18" height="18" rx="3" />
              <path d="M8 12h8M8 8h8M8 16h4" />
            </svg>
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-sm font-semibold" style={{ color: 'var(--color-text-dark)' }}>Recent / pending</p>
            <p className="text-xs" style={{ color: 'var(--color-text-muted)' }}>Internet bill due tomorrow</p>
          </div>
          <div className="flex items-center gap-1">
            <span className="text-sm font-semibold" style={{ color: 'var(--color-esewa-green)' }}>Pay now</span>
            <ChevronRightIcon size={16} style={{ color: 'var(--color-esewa-green)' }} />
          </div>
        </div>

        {/* ===== FOR YOU ===== */}
        <section className="px-4 sm:px-5 mt-6">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-base font-bold" style={{ color: 'var(--color-text-dark)' }}>For you</h3>
            <button className="text-sm font-semibold cursor-pointer bg-transparent border-none" style={{ color: 'var(--color-esewa-green)' }}>Edit</button>
          </div>
          <div
            className="rounded-xl p-2 grid grid-cols-3 sm:grid-cols-6 gap-2"
            style={{
              backgroundColor: 'var(--color-card)',
              boxShadow: 'var(--shadow-card)',
              border: '1px solid var(--color-border-light)',
            }}
          >
            {forYouItems.map((item, i) => (
              <button
                key={i}
                className="flex flex-col items-center gap-1 py-1 rounded-xl cursor-pointer bg-transparent border-none transition-all duration-200 hover:bg-gray-50 active:scale-95"
              >
                <div className="flex items-center justify-center mb-0.5">
                  <item.icon size={46} />
                </div>
                <span className="text-[11px] font-medium" style={{ color: 'var(--color-text-dark)' }}>{item.label}</span>
                <span className="text-[9px]" style={{ color: 'var(--color-text-muted)' }}>{item.sub}</span>
              </button>
            ))}
          </div>
        </section>

        {/* ===== MORE SERVICES ===== */}
        <section className="px-4 sm:px-5 mt-6">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-base font-bold" style={{ color: 'var(--color-text-dark)' }}>More services</h3>
            <button className="text-sm font-semibold cursor-pointer bg-transparent border-none" style={{ color: 'var(--color-esewa-green)' }}>View all</button>
          </div>
          <div
            className="rounded-xl p-2 grid grid-cols-5 gap-2"
            style={{
              backgroundColor: 'var(--color-card)',
              boxShadow: 'var(--shadow-card)',
              border: '1px solid var(--color-border-light)',
            }}
          >
            {moreServices.map((item, i) => (
              <button
                key={i}
                className="flex flex-col items-center gap-1 py-1 rounded-xl cursor-pointer bg-transparent border-none transition-all duration-200 hover:bg-gray-50 active:scale-95"
              >
                <div className="flex items-center justify-center mb-0.5">
                  <item.icon size={46} />
                </div>
                <span className="text-[10px] font-medium text-center leading-tight" style={{ color: 'var(--color-text-secondary)' }}>
                  {item.label}
                </span>
              </button>
            ))}
          </div>
        </section>

        {/* ===== RECENT ACTIVITY (from API) ===== */}
        <section className="px-4 sm:px-5 mt-6">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-base font-bold" style={{ color: 'var(--color-text-dark)' }}>Recent activity</h3>
            <button className="text-sm font-semibold cursor-pointer bg-transparent border-none" style={{ color: 'var(--color-esewa-green)' }}>View all</button>
          </div>
          <div
            className="rounded-2xl overflow-hidden"
            style={{
              backgroundColor: 'var(--color-card)',
              boxShadow: 'var(--shadow-card)',
              border: '1px solid var(--color-border-light)',
            }}
          >
            {recentActivity.length === 0 ? (
              <p className="text-sm text-center py-6" style={{ color: 'var(--color-text-muted)' }}>No recent activity</p>
            ) : (
              recentActivity.map((item, i) => {
                const isSecurity = item.type === 'security'
                const isWarning  = item.type === 'warning'
                return (
                  <div
                    key={i}
                    className="flex items-center gap-3 px-4 py-3 transition-colors duration-200 hover:bg-gray-50"
                    style={{ borderBottom: i < recentActivity.length - 1 ? '1px solid var(--color-border-light)' : 'none' }}
                  >
                    <div
                      className="w-10 h-10 rounded-full flex items-center justify-center flex-shrink-0"
                      style={{
                        backgroundColor: isSecurity ? '#F0FDF4' : isWarning ? '#FFF4ED' : '#EBF5FF',
                      }}
                    >
                      {isSecurity ? (
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#60BB46" strokeWidth="2" strokeLinecap="round">
                          <rect x="3" y="11" width="18" height="11" rx="2" />
                          <path d="M7 11V7a5 5 0 0 1 10 0v4" />
                        </svg>
                      ) : (
                        <svg
                          width="18" height="18" viewBox="0 0 24 24" fill="none"
                          stroke={isWarning ? '#F97316' : '#3B82F6'}
                          strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"
                          style={{ transform: isWarning ? 'none' : 'rotate(180deg)' }}
                        >
                          <line x1="12" y1="19" x2="12" y2="5" />
                          <polyline points="5 12 12 5 19 12" />
                        </svg>
                      )}
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-semibold truncate" style={{ color: 'var(--color-text-dark)' }}>{item.message}</p>
                      <p className="text-[11px]" style={{ color: 'var(--color-text-muted)' }}>{formatActivityTime(item.time)}</p>
                    </div>
                    <span
                      className="text-[10px] font-medium px-2 py-0.5 rounded-full flex-shrink-0"
                      style={{
                        backgroundColor: isSecurity ? '#F0F9ED' : isWarning ? '#FFF4ED' : '#EBF5FF',
                        color: isSecurity ? '#60BB46' : isWarning ? '#F97316' : '#3B82F6',
                      }}
                    >
                      {item.type}
                    </span>
                  </div>
                )
              })
            )}
          </div>
        </section>

        {/* Error fallback */}
        {dashError && (
          <p className="text-center text-sm mt-4" style={{ color: '#E92E30' }}>{dashError}</p>
        )}
      </div>

      {/* Bottom Nav */}
      <BottomNav />
    </div>
  )
}

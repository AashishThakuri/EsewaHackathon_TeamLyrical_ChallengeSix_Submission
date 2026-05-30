import { useLocation, useNavigate } from 'react-router-dom'
import { navItems } from '../data/navItems'
import * as Icons from '../icons/IconSet'
import scannerImg from '../assets/scanner.png'

/**
 * BottomNav - Fixed bottom navigation bar
 * "More" navigates to /more page
 */
export default function BottomNav() {
  const location = useLocation()
  const navigate = useNavigate()

  return (
    <nav
      className="sticky bottom-0 left-0 right-0 z-50 safe-area-bottom"
      style={{
        backgroundColor: 'var(--color-card)',
        boxShadow: 'var(--shadow-bottom-nav)',
        borderTop: '1px solid var(--color-border-light)',
        overflow: 'visible',
      }}
    >
      <div
        className="flex items-end justify-around px-1"
        style={{ overflow: 'visible', height: '75px' }}
      >
        {navItems.map((item) => {
          const IconComponent = Icons[item.icon]
          const isActive = location.pathname === item.path || location.pathname === '/more' && item.id === 'more'
          const isCenter = item.isCenter

          // ===== CENTER SCAN & PAY =====
          if (isCenter) {
            return (
              <div
                key={item.id}
                className="flex flex-col items-center relative z-10 cursor-pointer"
                style={{ width: '70px', alignSelf: 'flex-end', paddingBottom: '6px', transition: 'none', animation: 'none' }}
              >
                <img
                  src={scannerImg}
                  alt="Scan & Pay"
                  style={{
                    width: '200px',
                    height: '200px',
                    objectFit: 'contain',
                    position: 'absolute',
                    bottom: '-45px',
                    left: '50%',
                    transform: 'translateX(-50%) scale(1.6)',
                    pointerEvents: 'auto',
                    transition: 'none',
                    animation: 'none',
                  }}
                />
                <span className="text-[10px] sm:text-xs font-medium" style={{ color: 'var(--color-esewa-green)' }}>
                  {item.label}
                </span>
              </div>
            )
          }

          // ===== ALL NAV ITEMS (including More) =====
          const isHome   = item.id === 'home'
          const iconSize = isHome ? 36 : 56

          return (
            <button
              key={item.id}
              onClick={() => navigate(item.path)}
              className="group flex flex-col items-center gap-1 cursor-pointer bg-transparent border-none transition-all duration-300"
              style={{ paddingBottom: '4px', paddingTop: '10px' }}
            >
              <div
                className={`flex items-center justify-center rounded-2xl transition-colors duration-300 ${isActive ? 'bg-[#F0F9ED]' : 'group-hover:bg-[#F0F9ED]'}`}
                style={{ width: '44px', height: '44px', overflow: 'visible', flexShrink: 0 }}
              >
                {IconComponent && (
                  <IconComponent
                    size={iconSize}
                    className={`transition-colors duration-300 ${!isActive ? 'group-hover:!text-[#60BB46]' : ''}`}
                    style={{ color: isActive ? 'var(--color-esewa-green)' : 'var(--color-text-muted)' }}
                  />
                )}
              </div>
              <span
                className={`text-[10px] sm:text-xs font-medium transition-colors duration-300 ${!isActive ? 'group-hover:!text-[#60BB46]' : ''}`}
                style={{ color: isActive ? 'var(--color-esewa-green)' : 'var(--color-text-muted)' }}
              >
                {item.label}
              </span>
            </button>
          )
        })}
      </div>
    </nav>
  )
}

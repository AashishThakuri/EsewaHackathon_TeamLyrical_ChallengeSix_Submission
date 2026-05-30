import { HeadsetIcon, ChevronRightIcon } from '../icons/IconSet'

/**
 * HelpSupport - Help & Support card at the bottom of the home page
 * Shows headset icon, support text, and "Get Help" action
 */
export default function HelpSupport() {
  return (
    <div
      className="mx-4 sm:mx-5 rounded-2xl p-4 sm:p-5 flex items-center gap-3 transition-all duration-200 hover:shadow-md cursor-pointer"
      style={{
        backgroundColor: 'var(--color-card)',
        boxShadow: 'var(--shadow-card)',
        border: '1px solid var(--color-border-light)',
      }}
    >
      {/* Headset Icon */}
      <div
        className="w-11 h-11 sm:w-12 sm:h-12 rounded-full flex items-center justify-center flex-shrink-0"
        style={{ backgroundColor: 'var(--color-esewa-green-light)' }}
      >
        <HeadsetIcon size={22} style={{ color: 'var(--color-esewa-green)' }} />
      </div>

      {/* Text */}
      <div className="flex-1 min-w-0">
        <h3
          className="text-sm sm:text-base font-semibold"
          style={{ color: 'var(--color-text-dark)' }}
        >
          Help & Support
        </h3>
        <p
          className="text-xs sm:text-sm"
          style={{ color: 'var(--color-text-muted)' }}
        >
          We&apos;re here to help you 24/7
        </p>
      </div>

      {/* Action */}
      <div className="flex items-center gap-1 flex-shrink-0">
        <span
          className="text-sm font-medium hidden sm:inline"
          style={{ color: 'var(--color-esewa-green)' }}
        >
          Get Help
        </span>
        <ChevronRightIcon size={18} style={{ color: 'var(--color-esewa-green)' }} />
      </div>
    </div>
  )
}

import * as Icons from '../icons/IconSet'

/**
 * ServiceItem - Reusable service icon tile
 * Used in Quick Actions and Popular Services grids
 * Accepts icon name string and resolves to actual component
 */
export default function ServiceItem({ icon, label, color, bgColor, variant = 'default' }) {
  const IconComponent = Icons[icon]

  if (variant === 'quick-action') {
    return (
      <button
        className="flex flex-col items-center gap-0.5 group cursor-pointer bg-transparent border-none p-0 transition-transform duration-200 hover:scale-105 active:scale-95"
      >
        <div className="flex items-center justify-center h-14">
          {IconComponent && <IconComponent size={44} className="w-12 h-12 sm:w-14 sm:h-14" style={{ color: color }} />}
        </div>
        <span
          className="text-xs font-medium text-center leading-tight max-w-[76px]"
          style={{ color: 'var(--color-text-secondary)' }}
        >
          {label}
        </span>
      </button>
    )
  }

  // Default variant - Popular Services style (no circular bg anymore, just big icon)
  return (
    <button
      className="flex flex-col items-center gap-1.5 group cursor-pointer bg-transparent border-none p-0 transition-transform duration-200 hover:scale-105 active:scale-95"
    >
      <div className="flex items-center justify-center h-12">
        {IconComponent && <IconComponent size={40} className="w-10 h-10 sm:w-12 sm:h-12" style={{ color: color }} />}
      </div>
      <span
        className="text-[11px] sm:text-xs font-medium text-center leading-tight max-w-[72px]"
        style={{ color: 'var(--color-text-secondary)' }}
      >
        {label}
      </span>
    </button>
  )
}

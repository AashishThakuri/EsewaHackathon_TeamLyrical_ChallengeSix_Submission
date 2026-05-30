/**
 * SectionTitle - Reusable section header with optional action link
 * Used for "Quick Actions", "Popular Services" section headers
 */
export default function SectionTitle({ title, actionText, onAction }) {
  return (
    <div className="flex items-center justify-between mb-3">
      <h2
        className="font-semibold text-base"
        style={{ color: 'var(--color-text-dark)' }}
      >
        {title}
      </h2>
      {actionText && (
        <button
          onClick={onAction}
          className="text-sm font-medium cursor-pointer border-none bg-transparent"
          style={{ color: 'var(--color-esewa-green)' }}
        >
          {actionText}
        </button>
      )}
    </div>
  )
}

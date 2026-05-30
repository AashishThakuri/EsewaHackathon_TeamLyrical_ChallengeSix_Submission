import ServiceItem from './ServiceItem'

/**
 * ServiceGrid - Responsive grid layout for service items
 * Renders items from data arrays via .map()
 * Supports different column counts and variants
 */
export default function ServiceGrid({ services, columns = 4, variant = 'default' }) {
  const gridClass =
    variant === 'quick-action'
      ? 'grid grid-cols-4 gap-3 sm:gap-4'
      : `grid grid-cols-4 sm:grid-cols-5 gap-x-2 gap-y-4 sm:gap-x-3 sm:gap-y-5`

  return (
    <div className={gridClass}>
      {services.map((service) => (
        <ServiceItem
          key={service.id}
          icon={service.icon}
          label={service.label}
          color={service.color}
          bgColor={service.bgColor}
          variant={variant}
        />
      ))}
    </div>
  )
}

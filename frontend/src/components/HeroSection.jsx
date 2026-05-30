import illustration from '../assets/illustration1.png'
import sloganImg from '../assets/slogan.png'

/**
 * HeroSection - Welcome banner with illustration
 * Shows welcome text on the left and the eSewa Nepal illustration on the right
 * The illustration uses white gradient overlays to fade seamlessly into the background
 * Matches the eSewa app home screen hero area
 */
export default function HeroSection() {
  return (
    <section className="relative px-4 sm:px-5 pt-2 pb-1 overflow-hidden" style={{ minHeight: '120px' }}>
      {/* Text Content - left side */}
      <div className="relative z-10">
        <h1
          className="text-2xl sm:text-[1.7rem] font-bold leading-tight mb-1"
          style={{ color: 'var(--color-text-dark)' }}
        >
          Welcome to{' '}
          <span style={{ color: 'var(--color-esewa-green)' }}>eSewa</span>
        </h1>
        <p
          className="text-sm sm:text-base leading-relaxed max-w-[60%]"
          style={{ color: 'var(--color-text-muted)' }}
        >
          Pay bills, transfer money, and book services easily.
        </p>
        <img
          src={sloganImg}
          alt="सबै . सधैं . सँगै ."
          className="-mt-1"
          style={{ height: '42px', width: 'auto', objectFit: 'contain' }}
        />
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
        {/* The illustration image */}
        <img
          src={illustration}
          alt=""
          aria-hidden="true"
          className="w-full h-full object-cover object-right"
          style={{
            objectPosition: '60% center',
          }}
        />

        {/* White gradient overlay - fades from left to transparent on right */}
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
  )
}

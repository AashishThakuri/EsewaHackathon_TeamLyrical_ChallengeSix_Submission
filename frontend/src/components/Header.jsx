import esewaLogo from '../assets/esewa-logo.png'

/**
 * Header - Top navigation bar
 */
export default function Header() {
  return (
    <header className="flex items-center justify-between px-4 sm:px-5 pt-3 pb-2 safe-area-top">
      {/* eSewa Logo */}
      <div className="flex items-center">
        <img
          src={esewaLogo}
          alt="eSewa"
          className="h-9 sm:h-10 w-auto object-contain -ml-2"
        />
      </div>
    </header>
  )
}

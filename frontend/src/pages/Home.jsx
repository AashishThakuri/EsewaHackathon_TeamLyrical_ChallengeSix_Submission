import Header from '../components/Header'
import HeroSection from '../components/HeroSection'
import AccessCard from '../components/AccessCard'
import SectionTitle from '../components/SectionTitle'
import ServiceGrid from '../components/ServiceGrid'

import BottomNav from '../components/BottomNav'
import { quickActions } from '../data/quickActions'
import { popularServices } from '../data/popularServices'

/**
 * Home - Main dashboard/home page
 * Composes all sections: Header, Hero, Access Card, Quick Actions, Popular Services, Help, Bottom Nav
 * Content has bottom padding to avoid being hidden behind the fixed bottom nav
 */
export default function Home() {
  return (
    <div className="flex flex-col min-h-screen min-h-dvh">
      {/* Scrollable content */}
      <div className="flex-1 pb-24">
        <Header />

        <HeroSection />

        <AccessCard />

        {/* Quick Actions Section */}
        <section className="px-4 sm:px-5 mt-6">
          <SectionTitle title="Quick Actions" actionText="See All" />
          <ServiceGrid services={quickActions} variant="quick-action" />
        </section>

        {/* Popular Services Section */}
        <section className="px-4 sm:px-5 mt-6">
          <SectionTitle title="Popular Services" actionText="See All" />
          <div
            className="rounded-2xl p-4 sm:p-5"
            style={{
              backgroundColor: 'var(--color-card)',
              boxShadow: 'var(--shadow-card)',
              border: '1px solid var(--color-border-light)',
            }}
          >
            <ServiceGrid services={popularServices} variant="default" />
          </div>
        </section>

      </div>

      {/* Fixed Bottom Navigation */}
      <BottomNav />
    </div>
  )
}

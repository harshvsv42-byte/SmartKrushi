import React from 'react';
import { useLocation, Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { Home, Sprout, BarChart3, Landmark, User } from 'lucide-react';

const MobileBottomNav = () => {
  const { t } = useTranslation();
  const location = useLocation();

  const isHome = location.pathname === '/';
  const isCrops = location.pathname.startsWith('/crops');
  const isMarket = location.pathname === '/market';
  const isSchemes = location.pathname === '/schemes';
  const isProfile = location.pathname === '/profile';

  return (
    <nav className="fixed bottom-0 left-0 right-0 z-40 bg-white/95 backdrop-blur-md border-t border-gray-200/80 shadow-[0_-4px_20px_rgb(0,0,0,0.04)] pb-[max(env(safe-area-inset-bottom),8px)] pt-2 w-full">
      <div className="grid grid-cols-5 items-center max-w-[480px] mx-auto">

        {/* 1. હોમ (Home) */}
        <Link
          to="/"
          className={`flex flex-col items-center justify-center py-1 transition-colors ${
            isHome ? 'text-[#0B5D34]' : 'text-gray-400 hover:text-gray-600'
          }`}
        >
          <Home className={`w-5 h-5 ${isHome ? 'fill-current stroke-[#0B5D34]' : ''}`} />
          <span className={`text-[11px] mt-1 font-bold ${isHome ? 'text-[#0B5D34]' : 'text-gray-500'}`}>
            {t('home.bottomNav.home', 'હોમ')}
          </span>
        </Link>

        {/* 2. પાક (Crops) */}
        <Link
          to="/crops"
          className={`flex flex-col items-center justify-center py-1 transition-colors ${
            isCrops ? 'text-[#0B5D34]' : 'text-gray-400 hover:text-gray-600'
          }`}
        >
          <Sprout className="w-5 h-5" />
          <span className={`text-[11px] mt-1 font-semibold ${isCrops ? 'text-[#0B5D34]' : 'text-gray-500'}`}>
            {t('nav.crops', 'પાક')}
          </span>
        </Link>

        {/* 3. બજાર (Market) */}
        <Link
          to="/market"
          className={`flex flex-col items-center justify-center py-1 transition-colors ${
            isMarket ? 'text-[#0B5D34]' : 'text-gray-400 hover:text-gray-600'
          }`}
        >
          <BarChart3 className="w-5 h-5" />
          <span className={`text-[11px] mt-1 font-semibold ${isMarket ? 'text-[#0B5D34]' : 'text-gray-500'}`}>
            {t('home.bottomNav.stats', 'બજાર')}
          </span>
        </Link>

        {/* 4. યોજના (Schemes) */}
        <Link
          to="/schemes"
          className={`flex flex-col items-center justify-center py-1 transition-colors ${
            isSchemes ? 'text-[#0B5D34]' : 'text-gray-400 hover:text-gray-600'
          }`}
        >
          <Landmark className="w-5 h-5" />
          <span className={`text-[11px] mt-1 font-semibold ${isSchemes ? 'text-[#0B5D34]' : 'text-gray-500'}`}>
            {t('nav.schemes', 'યોજના')}
          </span>
        </Link>

        {/* 5. પ્રોફાઇલ (Profile) */}
        <Link
          to="/profile"
          className={`flex flex-col items-center justify-center py-1 transition-colors ${
            isProfile ? 'text-[#0B5D34]' : 'text-gray-400 hover:text-gray-600'
          }`}
        >
          <User className="w-5 h-5" />
          <span className={`text-[11px] mt-1 font-semibold ${isProfile ? 'text-[#0B5D34]' : 'text-gray-500'}`}>
            {t('home.bottomNav.myProfile', 'પ્રોફાઇલ')}
          </span>
        </Link>

      </div>
    </nav>
  );
};

export default MobileBottomNav;

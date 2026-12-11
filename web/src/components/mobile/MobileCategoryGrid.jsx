import React from 'react';
import { useTranslation } from 'react-i18next';
import {
  CloudSun,
  TrendingUp,
  Landmark,
  Info
} from 'lucide-react';
import {
  ClockDurationIcon,
  SoilMoneyIcon,
  LowRiskDocIcon,
  ProtectionShieldIcon
} from './CategoryIcons';

const MobileCategoryGrid = ({ onSelectCategory }) => {
  const { t } = useTranslation();

  const categories = [
    {
      id: 'duration',
      title: t('home.categories.duration', 'પાક & સમયગાળો'),
      icon: ClockDurationIcon,
      isCustomSvg: true,
      action: () => onSelectCategory('crops'),
    },
    {
      id: 'soil',
      title: t('home.categories.soil', 'માટી વિશ્લેષણ'),
      icon: SoilMoneyIcon,
      isCustomSvg: true,
      action: () => onSelectCategory('soil'),
    },
    {
      id: 'protection',
      title: t('home.categories.protection', 'રોગ નિદાન'),
      icon: ProtectionShieldIcon,
      isCustomSvg: true,
      action: () => onSelectCategory('diagnostics'),
    },
    {
      id: 'weather',
      title: t('nav.weather', 'હવામાન'),
      icon: CloudSun,
      iconColor: 'text-sky-600 bg-sky-50',
      action: () => onSelectCategory('weather'),
    },
    {
      id: 'market',
      title: t('nav.market', 'બજાર ભાવ'),
      icon: TrendingUp,
      iconColor: 'text-emerald-700 bg-emerald-50',
      action: () => onSelectCategory('market'),
    },
    {
      id: 'schemes',
      title: t('nav.schemes', 'સરકારી યોજના'),
      icon: Landmark,
      iconColor: 'text-amber-700 bg-amber-50',
      action: () => onSelectCategory('schemes'),
    },
    {
      id: 'lowRisk',
      title: t('home.categories.lowRisk', 'જોખમ ચેતવણી'),
      icon: LowRiskDocIcon,
      isCustomSvg: true,
      action: () => onSelectCategory('alerts'),
    },
    {
      id: 'about',
      title: t('nav.about', 'અમારા વિશે'),
      icon: Info,
      iconColor: 'text-teal-700 bg-teal-50',
      action: () => onSelectCategory('about'),
    },
  ];

  return (
    <div className="px-4 mt-6">
      {/* Section Title */}
      <h2 className="text-[17px] font-extrabold text-[#0B3B24] tracking-tight mb-3">
        {t('home.categoriesTitle', 'કેટેગરી પ્રમાણે રોકાણ')}
      </h2>

      {/* 2x4 Grid on phone, 4 columns on desktop */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3.5 md:gap-4">
        {categories.map((cat) => {
          const Icon = cat.icon;
          return (
            <button
              key={cat.id}
              type="button"
              onClick={cat.action}
              className="bg-white rounded-[20px] p-4 py-5 shadow-[0_4px_20px_rgb(0,0,0,0.03)] border border-gray-150/70 flex flex-col items-center justify-center text-center gap-2 hover:shadow-md hover:border-emerald-200 active:scale-[0.98] transition-all cursor-pointer group"
            >
              {cat.isCustomSvg ? (
                <div className="w-12 h-12 flex items-center justify-center group-hover:scale-105 transition-transform">
                  <Icon className="w-10 h-10" />
                </div>
              ) : (
                <div className={`w-12 h-12 rounded-2xl flex items-center justify-center group-hover:scale-105 transition-transform ${cat.iconColor}`}>
                  <Icon className="w-6 h-6" />
                </div>
              )}
              <span className="text-[14px] font-bold text-gray-800 tracking-tight mt-1">
                {cat.title}
              </span>
            </button>
          );
        })}
      </div>
    </div>
  );
};

export default MobileCategoryGrid;

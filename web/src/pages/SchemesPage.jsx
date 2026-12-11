import GovernmentSchemesWidget from '../components/market/GovernmentSchemesWidget';
import { useNavigate } from 'react-router-dom';
import { Landmark, ArrowLeft } from 'lucide-react';

const SchemesPage = () => {
  const navigate = useNavigate();

  return (
    <div className="w-full bg-[#F0F4F1] min-h-screen pb-20 md:pb-12">
      <div className="max-w-5xl mx-auto md:px-4 md:pt-4">

        {/* Green Header — consistent with Home, Weather, Soil, Market */}
        <header className="bg-[#0B5D34] text-white pt-4 pb-8 px-5 rounded-b-[32px] md:rounded-3xl shadow-sm">
          <div className="flex items-center justify-between">
            <button
              type="button"
              onClick={() => navigate(-1)}
              className="w-10 h-10 rounded-full bg-white/15 flex items-center justify-center text-white hover:bg-white/25 active:scale-95 transition-all cursor-pointer"
              aria-label="પાછા જાઓ"
            >
              <ArrowLeft className="w-5 h-5" />
            </button>

            <div className="text-center">
              <h1 className="text-[17px] font-extrabold tracking-tight">
                ગુજરાત કૃષિ યોજનાઓ (Yojana)
              </h1>
              <p className="text-[11px] text-emerald-200/80 font-medium mt-0.5">
                i-Khedut &amp; Government Subsidies
              </p>
            </div>

            <div className="w-10 h-10 rounded-full bg-white/15 flex items-center justify-center">
              <Landmark className="w-5 h-5 text-emerald-200" />
            </div>
          </div>

          <p className="text-center text-[12px] text-emerald-200/80 font-medium mt-3">
            ખેડૂતો માટે ગુજરાત અને કેન્દ્ર સરકારની તમામ સહાય અને સબસિડી યોજનાઓ
          </p>
        </header>

        {/* Content Area */}
        <div className="px-4 mt-4">
          <GovernmentSchemesWidget />
        </div>
      </div>
    </div>
  );
};

export default SchemesPage;

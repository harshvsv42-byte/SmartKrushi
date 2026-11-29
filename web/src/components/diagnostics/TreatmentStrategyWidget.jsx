import { Leaf, Beaker } from 'lucide-react';
import { useTranslation } from 'react-i18next';

const TreatmentStrategyWidget = ({ activeReport }) => {
  const { i18n } = useTranslation();
  const isGujarati = (i18n.language || 'gu') === 'gu';

  // Protocols from Gemini or fallbacks
  const organicList = (isGujarati && activeReport?.organic_protocol_gu && activeReport.organic_protocol_gu.length > 0)
    ? activeReport.organic_protocol_gu
    : (activeReport?.organic_protocol && activeReport.organic_protocol.length > 0)
      ? activeReport.organic_protocol
      : [
          isGujarati ? 'લીંબોળીનું તેલ (10,000 PPM) 2-3 મિ.લી./લિટર પાણીમાં છાંટવું' : 'Neem oil spray (5ml/L) on leaf underside',
          isGujarati ? 'જમીનમાં ટ્રાઇકોડર્મા વિરીડી (5 ગ્રામ/લિટર) નો ઉપયોગ કરવો' : 'Bio-fungicide Trichoderma viride application',
          isGujarati ? 'રોગિષ્ટ પાંદડાં તોડીને બાળી નાખવા' : 'Prune and safely isolate infected leaves'
        ];

  const industrialList = (isGujarati && activeReport?.industrial_protocol_gu && activeReport.industrial_protocol_gu.length > 0)
    ? activeReport.industrial_protocol_gu
    : (activeReport?.industrial_protocol && activeReport.industrial_protocol.length > 0)
      ? activeReport.industrial_protocol
      : [
          isGujarati ? 'મેન્કોઝેબ 75% WP @ 2.5 ગ્રામ પ્રતિ લિટર પાણીમાં છાંટવું' : 'Mancozeb 75% WP @ 2g/L broad spectrum spray',
          isGujarati ? '10-12 દિવસ પછી જરૂર જણાય તો ફરી છંટકાવ કરવો' : 'Repeat application after 10-12 days if humidity persists',
          isGujarati ? 'છંટકાવ સવારે અથવા સાંજે કરવો' : 'Avoid spraying during harsh midday sunlight'
        ];

  return (
    <div className="bg-[#FAFBFC] rounded-xl shadow-[0_2px_4px_rgba(0,0,0,0.02)] border border-[#E5E7EB] p-[24px]">
      <div className="flex items-center justify-between mb-[20px]">
        <h3 className="font-extrabold text-[16px] text-[#111827]">
          {isGujarati ? 'ઉપચાર અને દવા યોજના (Treatment Strategy)' : 'Treatment Strategy'}
        </h3>
        <span className="text-[11px] font-bold text-gray-400">
          {activeReport?.crop_name_gu || activeReport?.crop_name || 'Plant'}
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-[16px]">
        {/* Organic Protocol */}
        <div className="bg-white rounded-xl border border-[#E5E7EB] p-[20px] flex flex-col justify-between">
          <div>
            <div className="flex items-center gap-[8px] mb-[12px]">
              <Leaf className="w-[18px] h-[18px] text-[#0B5D34] stroke-[2]" />
              <h4 className="font-extrabold text-[14px] text-[#0B5D34]">
                {isGujarati ? '૧. જૈવિક / પ્રાકૃતિક ઉપાય (Organic Protocol)' : '1. Organic Protocol'}
              </h4>
            </div>
            <ul className="list-disc pl-[20px] text-[13px] text-[#4B5563] space-y-[8px] mb-[16px] marker:text-[#0B5D34]">
              {organicList.map((item, idx) => (
                <li key={idx} className="leading-relaxed">
                  {item}
                </li>
              ))}
            </ul>
          </div>
          <div className="pt-2 text-[11px] text-emerald-800 font-semibold bg-emerald-50 rounded-lg p-2 border border-emerald-100">
            🌱 {isGujarati ? 'પર્યાવરણ-મૈત્રીપૂર્ણ અને જમીનની ગુણવત્તા જાળવે છે' : 'Eco-friendly and preserves natural soil microbes'}
          </div>
        </div>

        {/* Industrial Protocol */}
        <div className="bg-white rounded-xl border border-[#E5E7EB] p-[20px] flex flex-col justify-between">
          <div>
            <div className="flex items-center gap-[8px] mb-[12px]">
              <Beaker className="w-[18px] h-[18px] text-[#111827] stroke-[2]" />
              <h4 className="font-extrabold text-[14px] text-[#111827]">
                {isGujarati ? '૨. રાસાયણિક / વિજ્ઞાનિક ઉપચાર (Chemical Protocol)' : '2. Industrial Protocol'}
              </h4>
            </div>
            <ul className="list-disc pl-[20px] text-[13px] text-[#4B5563] space-y-[8px] mb-[16px] marker:text-gray-400">
              {industrialList.map((item, idx) => (
                <li key={idx} className="leading-relaxed">
                  {item}
                </li>
              ))}
            </ul>
          </div>
          <div className="pt-2 text-[11px] text-amber-900 font-semibold bg-amber-50 rounded-lg p-2 border border-amber-100">
            ⚠️ {isGujarati ? 'માપ પ્રમાણે જ દવાનો ઉપયોગ કરવો અને રક્ષણાત્મક માસ્ક પહેરવો' : 'Adhere strictly to recommended dilution and wear protective gear'}
          </div>
        </div>
      </div>
    </div>
  );
};

export default TreatmentStrategyWidget;

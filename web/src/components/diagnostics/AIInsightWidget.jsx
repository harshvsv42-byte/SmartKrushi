import { BrainCircuit, Sparkles } from 'lucide-react';
import { useTranslation } from 'react-i18next';

const AIInsightWidget = ({ activeReport }) => {
  const { i18n } = useTranslation();
  const lang = i18n.language || 'gu';

  const isGujarati = lang === 'gu';
  const isHindi = lang === 'hi';

  const cropName = (isGujarati && activeReport?.crop_name_gu)
    ? activeReport.crop_name_gu
    : (activeReport?.crop_name || 'Crop');

  const disease = (isGujarati && activeReport?.disease_name_gu)
    ? activeReport.disease_name_gu
    : (activeReport?.disease_name || 'Plant Leaf Pattern');

  const insight = (isGujarati && activeReport?.ai_insight_gu)
    ? activeReport.ai_insight_gu
    : (activeReport?.ai_insight || `AI detected ${disease} on ${cropName}. Immediate containment recommended.`);

  const isGemini = activeReport?.is_gemini_detected;

  return (
    <div className="bg-[#FAFBFC] rounded-xl shadow-[0_2px_4px_rgba(0,0,0,0.02)] border-y border-r border-[#E5E7EB] border-l-[4px] border-l-[#0B5D34] p-[24px] h-full flex flex-col justify-between">
      <div>
        <div className="flex items-center justify-between mb-[12px]">
          <div className="flex items-center gap-[8px]">
            <BrainCircuit className="w-[18px] h-[18px] text-[#0B5D34] stroke-[2]" />
            <h3 className="font-bold text-[14px] text-[#111827]">
              {isGujarati ? 'AI નિદાન વિશ્લેષણ (AI Insight)' : 'AI Insight'}
            </h3>
          </div>

          {isGemini && (
            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-emerald-100 border border-emerald-300 text-emerald-800 text-[10px] font-extrabold uppercase">
              <Sparkles className="w-3 h-3 text-emerald-600" />
              Gemini Vision
            </span>
          )}
        </div>

        <div className="mb-2">
          <span className="text-[12px] font-bold text-gray-500 uppercase tracking-wide">
            {isGujarati ? 'ઓળખાયેલ રોગ:' : 'Detected Disease:'}
          </span>{' '}
          <span className="text-[14px] font-extrabold text-[#0B5D34]">
            {disease}
          </span>
          {activeReport?.crop_name && (
            <span className="text-[12px] text-gray-500 ml-1">
              ({cropName})
            </span>
          )}
        </div>

        <p className="text-[13px] text-[#4B5563] leading-[1.6]">
          {insight}
        </p>
      </div>

      <div className="mt-4 pt-3 border-t border-gray-100 flex items-center justify-between text-[11px] text-gray-500">
        <span>
          {isGujarati ? 'ચોક્કસતા દર (Accuracy):' : 'Certainty:'}{' '}
          <strong className="text-gray-800">
            {activeReport?.confidence_score ? `${Math.round(activeReport.confidence_score * 100)}%` : '92%'}
          </strong>
        </span>
        <span>
          {isGujarati ? 'અસરગ્રસ્ત પાન વિસ્તાર:' : 'Foliage Area:'}{' '}
          <strong className="text-gray-800">
            {activeReport?.affected_area_percent ? `${activeReport.affected_area_percent}%` : '10%'}
          </strong>
        </span>
      </div>
    </div>
  );
};

export default AIInsightWidget;

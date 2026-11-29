import { useRef, useState } from 'react';
import { Search, Zap, Upload, Camera, AlertTriangle, Loader2, Sparkles } from 'lucide-react';
import { useTranslation } from 'react-i18next';

const ImageAnalysisView = ({ activeReport, onUpload, uploading }) => {
  const { i18n } = useTranslation();
  const isGujarati = (i18n.language || 'gu') === 'gu';

  const fileInputRef = useRef(null);
  const cameraInputRef = useRef(null);
  const [previewUrl, setPreviewUrl] = useState(null);

  const handleFileChange = (e) => {
    const file = e.target.files?.[0];
    if (file) {
      setPreviewUrl(URL.createObjectURL(file));
      if (onUpload) {
        onUpload(file);
      }
    }
  };

  // If backend returns a media URL (e.g. /media/diagnostics/...) attach server origin if needed
  let serverImage = activeReport?.image_url;
  if (serverImage && serverImage.startsWith('/media/')) {
    serverImage = `http://127.0.0.1:8000${serverImage}`;
  }

  const currentImage = previewUrl || serverImage || '/images/late_blight.png';
  const diseaseName = (isGujarati && activeReport?.disease_name_gu)
    ? activeReport.disease_name_gu
    : (activeReport?.disease_name || 'LATE BLIGHT');

  const isGemini = activeReport?.is_gemini_detected;

  return (
    <div className="relative w-full h-[320px] rounded-2xl overflow-hidden shadow-[0_4px_6px_rgba(0,0,0,0.05)] border border-[#E5E7EB] bg-black">
      {/* Hidden file inputs */}
      <input
        type="file"
        ref={fileInputRef}
        accept="image/*"
        className="hidden"
        onChange={handleFileChange}
      />
      <input
        type="file"
        ref={cameraInputRef}
        accept="image/*"
        capture="environment"
        className="hidden"
        onChange={handleFileChange}
      />

      {/* Background Image */}
      <img
        src={currentImage}
        alt={diseaseName}
        className="absolute inset-0 w-full h-full object-cover object-center"
        onError={(e) => {
          e.currentTarget.src = '/images/late_blight.png';
        }}
      />

      {/* Gradient Overlay for better text readability at the bottom */}
      <div className="absolute inset-x-0 bottom-0 h-1/2 bg-gradient-to-t from-black/85 via-black/40 to-transparent"></div>

      {/* Top badges */}
      <div className="absolute top-4 right-4 z-20 flex items-center gap-2">
        {isGemini ? (
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-600/90 backdrop-blur-md text-white text-[11px] font-extrabold uppercase shadow-sm">
            <Sparkles className="w-3.5 h-3.5" />
            Gemini Vision 2.5
          </span>
        ) : (
          <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-black/50 backdrop-blur-md text-white/90 text-[11px] font-bold uppercase">
            AI Scanner
          </span>
        )}
      </div>

      {/* Uploading Overlay */}
      {uploading && (
        <div className="absolute inset-0 bg-black/75 backdrop-blur-sm flex flex-col items-center justify-center gap-3 z-30">
          <Loader2 className="w-9 h-9 text-emerald-400 animate-spin" />
          <span className="text-white text-[15px] font-bold tracking-wide">
            {isGujarati ? 'Gemini AI વડે પાનના રોગનું વિશ્લેષણ ચાલુ છે...' : 'Analyzing foliage with Gemini Vision AI...'}
          </span>
          <span className="text-emerald-200 text-[12px]">
            {isGujarati ? 'રોગના લક્ષણો અને ઉપાયો તૈયાર થઈ રહ્યા છે' : 'Detecting pathogen, symptoms, and organic treatments'}
          </span>
        </div>
      )}

      {/* Bounding Box overlay */}
      {!uploading && (
        <div className="absolute top-[22%] left-[25%] w-[50%] h-[48%] border-[2px] border-emerald-400 rounded-lg pointer-events-none shadow-[0_0_20px_rgba(52,211,153,0.4)]">
          {/* Label tag */}
          <div className="absolute top-0 left-0 -mt-[1px] -ml-[1px] bg-emerald-600 text-white text-[11px] font-bold px-[10px] py-[4px] rounded-br-lg rounded-tl-sm flex items-center gap-[5px] tracking-wide shadow-xs">
            <AlertTriangle className="w-[12px] h-[12px] stroke-[2.5]" />
            <span>{diseaseName}</span>
          </div>
        </div>
      )}

      {/* Bottom Left status */}
      <div className="absolute bottom-[20px] left-[20px] flex flex-col gap-1 z-20">
        <span className="text-emerald-300 text-[11px] font-black tracking-wider uppercase flex items-center gap-1.5">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
          {isGujarati ? 'AI ફોટો સ્કેનર' : 'REAL-TIME SCAN'}
        </span>
        <span className="text-white/90 text-[13px] font-bold">
          {activeReport?.crop_name_gu || activeReport?.crop_name || 'પાક વિશ્લેષણ'}
        </span>
      </div>

      {/* Bottom Right upload controls */}
      <div className="absolute bottom-[16px] right-[16px] flex items-center gap-2 z-20">
        <button
          type="button"
          onClick={() => fileInputRef.current?.click()}
          disabled={uploading}
          className="flex items-center gap-2 bg-white/20 hover:bg-white/30 backdrop-blur-md text-white text-[12px] font-bold px-3.5 py-2 rounded-xl transition-all border border-white/30 cursor-pointer active:scale-95"
          title="ગેલેરીમાંથી ફોટો પસંદ કરો"
        >
          <Upload className="w-4 h-4" />
          <span>{isGujarati ? 'ફોટો અપલોડ' : 'Upload'}</span>
        </button>

        <button
          type="button"
          onClick={() => cameraInputRef.current?.click()}
          disabled={uploading}
          className="flex items-center gap-2 bg-[#0B5D34] hover:bg-[#084828] text-white text-[12px] font-bold px-4 py-2 rounded-xl transition-all border border-emerald-400/30 cursor-pointer active:scale-95 shadow-md"
          title="લાઇવ કેમેરાથી ફોટો પાડો"
        >
          <Camera className="w-4 h-4" />
          <span>{isGujarati ? 'કેમેરા' : 'Camera'}</span>
        </button>
      </div>
    </div>
  );
};

export default ImageAnalysisView;

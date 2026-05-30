import homeImg from '../assets/home.png';
import airlinesImg from '../assets/airlines.png';
import governmentImg from '../assets/government.png';
import healthImg from '../assets/health.png';
import hotelImg from '../assets/hotel.png';
import internationalImg from '../assets/international.png';
import moreImg from '../assets/more.png';
import statementImg from '../assets/statement.png';
import supportImg from '../assets/support.png';
import trafficFineImg from '../assets/traffic fine.png';

import bankTransferImg from '../assets/bank transfer.png';
import electricityImg from '../assets/electricity.png';
import internetImg from '../assets/internet.png';
import khanepaniImg from '../assets/khanepani.png';
import loadMoneyImg from '../assets/load money.png';
import remittanceImg from '../assets/remitance.png';
import sendMoneyImg from '../assets/send money.png';
import topupDataImg from '../assets/topup and data.png';
import scannerImg from '../assets/scanner.png';

﻿// eSewa Icon Set â€” Matching official eSewa icon style
// Each icon accepts { size = 24, className = '', style = {} }
// Icons use currentColor for stroke/fill control via parent color

// ===== QUICK ACTION ICONS =====

export const LoadMoneyIcon = ({ size = 24, className = '', style = {} }) => (
  <img src={loadMoneyImg} width={size} height={size} alt="Load Money" className={`object-contain ${className}`} style={style} />
);



export const SendMoneyIcon = ({ size = 24, className = '', style = {} }) => (
  <img src={sendMoneyImg} width={size} height={size} alt="Send Money" className={`object-contain ${className}`} style={{...style, transform: 'scale(1.15)'}} />
);



export const BankTransferIcon = ({ size = 24, className = '', style = {} }) => (
  <img src={bankTransferImg} width={size} height={size} alt="Bank Transfer" className={`object-contain ${className}`} style={style} />
);



export const RemittanceIcon = ({ size = 24, className = '', style = {} }) => (
  <img src={remittanceImg} width={size} height={size} alt="Remittance" className={`object-contain ${className}`} style={style} />
);



// ===== POPULAR SERVICE ICONS =====

export const TopupDataIcon = ({ size = 24, className = '', style = {} }) => (
  <img src={topupDataImg} width={size} height={size} alt="Topup & Data" className={`object-contain ${className}`} style={style} />
);



export const ElectricityIcon = ({ size = 24, className = '', style = {} }) => (
  <img src={electricityImg} width={size} height={size} alt="Electricity" className={`object-contain ${className}`} style={style} />
);



export const KhanePaniIcon = ({ size = 24, className = '', style = {} }) => (
  <img src={khanepaniImg} width={size} height={size} alt="KhanePani" className={`object-contain ${className}`} style={style} />
);



export const InternetIcon = ({ size = 24, className = '', style = {} }) => (
  <img src={internetImg} width={size} height={size} alt="Internet" className={`object-contain ${className}`} style={style} />
);



export const GovtPaymentIcon = ({ size = 24, className = '', style = {} }) => (
  <img src={governmentImg} width={size} height={size} alt="Govt Payment" className={`object-contain ${className}`} style={style} />
);



export const TrafficFineIcon = ({ size = 24, className = '', style = {} }) => (
  <img src={trafficFineImg} width={size} height={size} alt="Traffic Fine" className={`object-contain ${className}`} style={style} />
);



export const HealthIcon = ({ size = 24, className = '', style = {} }) => (
  <img src={healthImg} width={size} height={size} alt="Health" className={`object-contain ${className}`} style={style} />
);



export const AirlinesIcon = ({ size = 24, className = '', style = {} }) => (
  <img src={airlinesImg} width={size} height={size} alt="Airlines" className={`object-contain ${className}`} style={style} />
);



export const HotelsIcon = ({ size = 24, className = '', style = {} }) => (
  <img src={hotelImg} width={size} height={size} alt="Hotels" className={`object-contain ${className}`} style={style} />
);



// ===== BOTTOM NAV ICONS =====

export const HomeIcon = ({ size = 24, className = '', style = {} }) => (
  <img src={homeImg} width={size} height={size} alt="Home" className={`object-contain ${className}`} style={style} />
);

export const HomeOutlineIcon = HomeIcon;


export const StatementIcon = ({ size = 24, className = '', style = {} }) => (
  <img src={statementImg} width={size} height={size} alt="Statement" className={`object-contain ${className}`} style={style} />
);



export const ScanPayIcon = ({ size = 24, className = '', style = {} }) => (
  <img src={scannerImg} width={size} height={size} alt="Scan & Pay" className={`object-contain ${className}`} style={style} />
);

export const SupportIcon = ({ size = 24, className = '', style = {} }) => (
  <img src={supportImg} width={size} height={size} alt="Support" className={`object-contain ${className}`} style={style} />
);



export const MoreIcon = ({ size = 24, className = '', style = {} }) => (
  <img src={moreImg} width={size} height={size} alt="More" className={`object-contain ${className}`} style={style} />
);



// ===== UTILITY ICONS =====

export const HeadsetIcon = ({ size = 24, className = '', style = {} }) => (
  <svg xmlns="http://www.w3.org/2000/svg" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} strokeLinecap="round" strokeLinejoin="round" className={className} style={style}>
    <path d="M3 18v-6a9 9 0 0118 0v6" />
    <path d="M21 19a2 2 0 01-2 2h-1a2 2 0 01-2-2v-3a2 2 0 012-2h3v5z" />
    <path d="M3 19a2 2 0 002 2h1a2 2 0 002-2v-3a2 2 0 00-2-2H3v5z" />
  </svg>
);

export const ChevronRightIcon = ({ size = 24, className = '', style = {} }) => (
  <svg xmlns="http://www.w3.org/2000/svg" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" className={className} style={style}>
    <polyline points="9 18 15 12 9 6" />
  </svg>
);

export const NotificationIcon = ({ size = 24, className = '', style = {} }) => (
  <svg xmlns="http://www.w3.org/2000/svg" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} strokeLinecap="round" strokeLinejoin="round" className={className} style={style}>
    <path d="M18 8A6 6 0 006 8c0 7-3 9-3 9h18s-3-2-3-9" />
    <path d="M13.73 21a2 2 0 01-3.46 0" />
    <circle cx="18" cy="4" r="3" fill="currentColor" stroke="none" />
  </svg>
);

export const CustomerServiceIcon = ({ size = 24, className = '', style = {} }) => (
  <svg xmlns="http://www.w3.org/2000/svg" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} strokeLinecap="round" strokeLinejoin="round" className={className} style={style}>
    <path d="M3 18v-6a9 9 0 0118 0v6" />
    <path d="M21 19a2 2 0 01-2 2h-1a2 2 0 01-2-2v-3a2 2 0 012-2h3v5z" />
    <path d="M3 19a2 2 0 002 2h1a2 2 0 002-2v-3a2 2 0 00-2-2H3v5z" />
    <circle cx="18" cy="4" r="2" fill="currentColor" stroke="none" opacity="0.6" />
  </svg>
);

// ===== AUTH / LOGIN ICONS =====

export const LoginIcon = ({ size = 24, className = '', style = {} }) => (
  <svg xmlns="http://www.w3.org/2000/svg" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} strokeLinecap="round" strokeLinejoin="round" className={className} style={style}>
    <path d="M15 3h4a2 2 0 012 2v14a2 2 0 01-2 2h-4" />
    <polyline points="10 17 15 12 10 7" />
    <line x1="15" y1="12" x2="3" y2="12" />
  </svg>
);

export const PersonPlusIcon = ({ size = 24, className = '', style = {} }) => (
  <svg xmlns="http://www.w3.org/2000/svg" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} strokeLinecap="round" strokeLinejoin="round" className={className} style={style}>
    <path d="M16 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2" />
    <circle cx="8.5" cy="7" r="4" />
    <line x1="20" y1="8" x2="20" y2="14" />
    <line x1="23" y1="11" x2="17" y2="11" />
  </svg>
);

export const CloseIcon = ({ size = 24, className = '', style = {} }) => (
  <svg xmlns="http://www.w3.org/2000/svg" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" className={className} style={style}>
    <line x1="18" y1="6" x2="6" y2="18" />
    <line x1="6" y1="6" x2="18" y2="18" />
  </svg>
);

export const PhoneIcon = ({ size = 24, className = '', style = {} }) => (
  <svg xmlns="http://www.w3.org/2000/svg" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} strokeLinecap="round" strokeLinejoin="round" className={className} style={style}>
    <rect x="5" y="2" width="14" height="20" rx="3" />
    <line x1="12" y1="18" x2="12" y2="18.01" strokeWidth={2} />
  </svg>
);

export const LockIcon = ({ size = 24, className = '', style = {} }) => (
  <svg xmlns="http://www.w3.org/2000/svg" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} strokeLinecap="round" strokeLinejoin="round" className={className} style={style}>
    <rect x="3" y="11" width="18" height="11" rx="2" />
    <path d="M7 11V7a5 5 0 0110 0v4" />
    <circle cx="12" cy="16" r="1" fill="currentColor" stroke="none" />
  </svg>
);

export const EyeIcon = ({ size = 24, className = '', style = {} }) => (
  <svg xmlns="http://www.w3.org/2000/svg" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} strokeLinecap="round" strokeLinejoin="round" className={className} style={style}>
    <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8S1 12 1 12z" />
    <circle cx="12" cy="12" r="3" />
  </svg>
);

export const EyeOffIcon = ({ size = 24, className = '', style = {} }) => (
  <svg xmlns="http://www.w3.org/2000/svg" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} strokeLinecap="round" strokeLinejoin="round" className={className} style={style}>
    <path d="M17.94 17.94A10.07 10.07 0 0112 20c-7 0-11-8-11-8a18.45 18.45 0 015.06-5.94" />
    <path d="M9.9 4.24A9.12 9.12 0 0112 4c7 0 11 8 11 8a18.5 18.5 0 01-2.16 3.19" />
    <path d="M14.12 14.12a3 3 0 11-4.24-4.24" />
    <line x1="1" y1="1" x2="23" y2="23" />
  </svg>
);

export const EmailIcon = ({ size = 24, className = '', style = {} }) => (
  <svg xmlns="http://www.w3.org/2000/svg" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} strokeLinecap="round" strokeLinejoin="round" className={className} style={style}>
    <rect x="2" y="4" width="20" height="16" rx="2" />
    <polyline points="22 7 12 14 2 7" />
  </svg>
);

export const FingerprintIcon = ({ size = 24, className = '', style = {} }) => (
  <svg xmlns="http://www.w3.org/2000/svg" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} strokeLinecap="round" strokeLinejoin="round" className={className} style={style}>
    <path d="M12 10a2 2 0 00-2 2c0 1.02-.1 2.51-.26 4" />
    <path d="M14 13.12c0 2.38-.42 4.73-1.26 6.88" />
    <path d="M17.29 21.02c.12-.6.43-2.3.5-3.02.12-1.16.18-2.13.18-2.95a5.7 5.7 0 00-.82-3.05" />
    <path d="M2 12a10 10 0 0118-6" />
    <path d="M2 16.13c.82 3.06 2.84 5.22 4.88 6.37" />
    <path d="M4.65 19.5C4.35 18.16 4 16.37 4 14.49a8 8 0 0116-.68" />
    <path d="M8.56 19.28a27 27 0 01-.46-5.28 4 4 0 018-.63" />
    <path d="M22 12.7c-.13 2.53-.73 4.93-1.73 7.13" />
  </svg>
);

export const CheckboxIcon = ({ size = 24, className = '', style = {} }) => (
  <svg xmlns="http://www.w3.org/2000/svg" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} strokeLinecap="round" strokeLinejoin="round" className={className} style={style}>
    <rect x="3" y="3" width="18" height="18" rx="3" />
  </svg>
);

export const CheckboxCheckedIcon = ({ size = 24, className = '', style = {} }) => (
  <svg xmlns="http://www.w3.org/2000/svg" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} strokeLinecap="round" strokeLinejoin="round" className={className} style={style}>
    <rect x="3" y="3" width="18" height="18" rx="3" />
    <polyline points="9 12 11 14 15 10" />
  </svg>
);

export const ShieldLockIcon = ({ size = 24, className = '', style = {} }) => (
  <svg xmlns="http://www.w3.org/2000/svg" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} strokeLinecap="round" strokeLinejoin="round" className={className} style={style}>
    <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
    <rect x="9" y="11" width="6" height="5" rx="1" />
    <path d="M10 11V9a2 2 0 114 0v2" />
  </svg>
);

export const SearchIcon = ({ size = 24, className = '', style = {} }) => (
  <svg xmlns="http://www.w3.org/2000/svg" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} strokeLinecap="round" strokeLinejoin="round" className={className} style={style}>
    <circle cx="11" cy="11" r="8" />
    <line x1="21" y1="21" x2="16.65" y2="16.65" />
  </svg>
);


export const IntlAirlinesIcon = ({ size = 24, className = '', style = {} }) => (
  <img src={internationalImg} width={size} height={size} alt="Intl Airlines" className={`object-contain ${className}`} style={style} />
);


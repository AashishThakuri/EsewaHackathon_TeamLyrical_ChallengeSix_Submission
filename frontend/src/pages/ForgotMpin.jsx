import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  apiRecoveryStart,
  apiRiskEvaluate,
  apiVerifyLayer1,
  apiBeginLayer2,
  apiVerifyLayer2,
  apiVerifyLayer3,
  apiSendOtp,
  apiVerifyOtp,
  apiSetNewMpin,
} from '../api/api'
import esewaLogo from '../assets/esewa-logo.png'
import illustration3 from '../assets/illustrationo3.png'
import illustration4 from '../assets/illustration4.png'
import illustration5 from '../assets/illustration5.png'
import {
  ChevronRightIcon,
  FingerprintIcon,
  HeadsetIcon,
  LockIcon,
  ShieldLockIcon,
} from '../icons/IconSet'

const S = {
  PHONE: 'phone',
  ANALYSING: 'analysing',
  METHODS: 'methods',
  LAYER1: 'layer1',
  LAYER2: 'layer2',
  LAYER3: 'layer3',
  OTP_SEND: 'otp_send',
  OTP_VERIFY: 'otp_verify',
  SET_MPIN: 'set_mpin',
  SUCCESS: 'success',
  BLOCKED: 'blocked',
}

const LAYER_META = {
  kyc_question: {
    label: 'KYC question',
    detail: 'Answer your saved security question.',
    step: 'layer_1_kyc_question',
    icon: 'question',
  },
  biometric_or_device_credential: {
    label: 'Device biometric or PIN',
    detail: 'Confirm with phone lock, fingerprint, or Face ID.',
    step: 'layer_2',
    icon: 'device',
  },
  strong_identity_verification: {
    label: 'Selfie or citizenship',
    detail: 'Use selfie or citizenship document verification.',
    step: 'layer_3',
    icon: 'identity',
  },
  otp_verification: {
    label: 'SMS OTP',
    detail: 'Receive a final verification code.',
    step: 'otp_verification',
    icon: 'otp',
  },
}

const IDENTITY_ROUTES = {
  CITIZENSHIP: 'nagarikta_verification',
  SELFIE: 'selfie_liveness_verification',
}

const GlobeIcon = ({ size = 24, style = {} }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={style}>
    <circle cx="12" cy="12" r="10" />
    <line x1="2" y1="12" x2="22" y2="12" />
    <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z" />
  </svg>
)

const ChevronDownIcon = ({ size = 24, style = {} }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={style}>
    <polyline points="6 9 12 15 18 9" />
  </svg>
)

const ArrowLeftIcon = ({ size = 24, style = {} }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={style}>
    <line x1="19" y1="12" x2="5" y2="12" />
    <polyline points="12 19 5 12 12 5" />
  </svg>
)

const ShieldCheckIcon = ({ size = 24, style = {} }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={style}>
    <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
    <path d="M9 12l2 2 4-4" />
  </svg>
)

const QuestionIcon = ({ size = 22, style = {} }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={style}>
    <circle cx="12" cy="12" r="10" />
    <path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 2.4-3 4" />
    <line x1="12" y1="17" x2="12.01" y2="17" />
  </svg>
)

const IdIcon = ({ size = 22, style = {} }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={style}>
    <rect x="3" y="4" width="18" height="16" rx="2" />
    <circle cx="9" cy="10" r="2" />
    <path d="M15 8h2M15 12h2M7 16h10" />
  </svg>
)

const OtpIcon = ({ size = 22, style = {} }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={style}>
    <rect x="4" y="5" width="16" height="14" rx="2" />
    <path d="M8 11h.01M12 11h.01M16 11h.01M8 15h8" />
  </svg>
)

function collectBrowserSignals(eventName, previousRisk) {
  const nav = window.navigator || {}
  const scr = window.screen || {}
  const tzOffset = -(new Date().getTimezoneOffset())

  return {
    risk_event: eventName,
    screen_width: scr.width || null,
    screen_height: scr.height || null,
    tz_offset_minutes: tzOffset,
    language: nav.language || 'unknown',
    platform: nav.platform || 'unknown',
    user_agent: nav.userAgent || 'unknown',
    cookie_enabled: nav.cookieEnabled || false,
    touch_points: nav.maxTouchPoints || 0,
    device_memory_gb: nav.deviceMemory || null,
    connection_type: nav.connection?.effectiveType || 'unknown',
    login_hour_utc: new Date().getUTCHours(),
  }
}

function deviceId() {
  const nav = window.navigator || {}
  const scr = window.screen || {}
  return `web:${nav.platform || 'unknown'}:${scr.width || 0}x${scr.height || 0}`
}

function osVersion() {
  const ua = window.navigator?.userAgent || ''
  if (/Android/i.test(ua)) return 'Android web'
  if (/iPhone|iPad|iPod/i.test(ua)) return 'iOS web'
  if (/Windows/i.test(ua)) return 'Windows web'
  if (/Mac/i.test(ua)) return 'macOS web'
  return 'Web browser'
}

function stepForBackendStep(nextStep) {
  if (nextStep === 'layer_1_kyc_question') return S.LAYER1
  if (nextStep === 'layer_2') return S.LAYER2
  if (nextStep === 'layer_3') return S.LAYER3
  if (nextStep === 'otp_verification') return S.OTP_SEND
  if (nextStep === 'blocked') return S.BLOCKED
  return S.PHONE
}

function devicePromptText() {
  const ua = window.navigator?.userAgent || ''
  if (/iPhone|iPad|iPod/i.test(ua)) {
    return 'Use Face ID, Touch ID, or your device passcode to continue.'
  }
  if (/Android/i.test(ua)) {
    return 'Use fingerprint, face unlock, or your device PIN to continue.'
  }
  if (/Windows/i.test(ua)) {
    return 'Use Windows Hello, your security key, or a saved passkey to continue.'
  }
  if (/Mac/i.test(ua)) {
    return 'Use Touch ID, your security key, or a saved passkey to continue.'
  }
  return 'Use your browser passkey, security key, or device lock to continue.'
}

function base64UrlToBytes(value) {
  const padded = value + '='.repeat((4 - (value.length % 4)) % 4)
  const binary = window.atob(padded.replace(/-/g, '+').replace(/_/g, '/'))
  const bytes = new Uint8Array(binary.length)
  for (let i = 0; i < binary.length; i += 1) bytes[i] = binary.charCodeAt(i)
  return bytes
}

function bytesToBase64Url(value) {
  const bytes = value instanceof Uint8Array ? value : new Uint8Array(value)
  let binary = ''
  bytes.forEach((byte) => { binary += String.fromCharCode(byte) })
  return window.btoa(binary).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/g, '')
}

async function createDeviceCredentialProof(challengeData, phone) {
  if (!window.PublicKeyCredential || !navigator.credentials?.create) {
    throw new Error('Device verification is not available on this browser.')
  }

  const userId = new Uint8Array(16)
  window.crypto.getRandomValues(userId)

  const credential = await navigator.credentials.create({
    publicKey: {
      challenge: base64UrlToBytes(challengeData.challenge),
      rp: { name: 'eSewa' },
      user: {
        id: userId,
        name: phone || 'esewa-user',
        displayName: 'eSewa user',
      },
      pubKeyCredParams: [
        { type: 'public-key', alg: -7 },
        { type: 'public-key', alg: -257 },
      ],
      authenticatorSelection: {
        authenticatorAttachment: 'platform',
        userVerification: 'required',
        residentKey: 'discouraged',
        requireResidentKey: false,
      },
      timeout: challengeData.timeout_ms || 60000,
      attestation: 'none',
    },
  })

  if (!credential?.response?.clientDataJSON || !credential?.response?.attestationObject) {
    throw new Error('Device verification was not completed.')
  }

  return {
    challenge_token: challengeData.challenge_token,
    credential_id: bytesToBase64Url(credential.rawId),
    client_data_json: bytesToBase64Url(credential.response.clientDataJSON),
    attestation_object: bytesToBase64Url(credential.response.attestationObject),
  }
}

async function sha256Hex(file) {
  if (!window.crypto?.subtle) throw new Error('File verification is not available in this browser.')
  const hash = await window.crypto.subtle.digest('SHA-256', await file.arrayBuffer())
  return Array.from(new Uint8Array(hash)).map((b) => b.toString(16).padStart(2, '0')).join('')
}

const Spinner = () => (
  <svg className="animate-spin" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
    <circle cx="12" cy="12" r="10" strokeOpacity="0.25" />
    <path d="M12 2a10 10 0 0 1 10 10" />
  </svg>
)

const Btn = ({ children, loading, danger, outline, disabled, ...props }) => (
  <button
    className="w-full flex items-center justify-center gap-2 py-3.5 rounded-xl font-semibold text-sm cursor-pointer transition-all duration-200 hover:opacity-90 active:scale-[0.98]"
    style={{
      backgroundColor: danger ? '#dc2626' : outline ? 'transparent' : '#60BB46',
      color: outline ? '#60BB46' : 'white',
      border: outline ? '1.5px solid #60BB46' : 'none',
      opacity: loading || disabled ? 0.65 : 1,
    }}
    disabled={loading || disabled}
    {...props}
  >
    {loading ? <><Spinner />Please wait...</> : children}
  </button>
)

const Field = ({ icon: Icon, ...props }) => (
  <div className="flex items-center gap-3 px-4 py-3 rounded-xl focus-within:ring-2 focus-within:ring-[#60BB46]/30"
    style={{ backgroundColor: '#f9fafb', border: '1px solid #e5e7eb' }}>
    {Icon && <Icon size={18} style={{ color: '#9ca3af', flexShrink: 0 }} />}
    <input className="flex-1 bg-transparent border-none outline-none text-sm min-w-0" style={{ color: '#111827' }} {...props} />
  </div>
)

const ErrMsg = ({ msg }) => msg
  ? <p className="text-xs mt-3 text-center" style={{ color: '#dc2626' }}>{msg}</p>
  : null

function LayerIcon({ type, color = '#60BB46' }) {
  if (type === 'question') return <QuestionIcon size={22} style={{ color }} />
  if (type === 'device') return <FingerprintIcon size={23} style={{ color }} />
  if (type === 'identity') return <IdIcon size={22} style={{ color }} />
  return <OtpIcon size={22} style={{ color }} />
}

function methodState(layerKey, riskResult) {
  if (!riskResult) return 'locked'
  if (riskResult.current_step === 'blocked') return 'blocked'
  if (layerKey === 'otp_verification' && riskResult.current_step === 'otp_verification') return 'current'
  if (riskResult.passed_layers?.includes(layerKey)) return 'passed'
  if (riskResult.current_step === LAYER_META[layerKey].step) return 'current'
  if (riskResult.required_layers?.includes(layerKey)) return 'locked'
  return 'not_required'
}

function statusText(state) {
  if (state === 'current') return 'Start now'
  if (state === 'passed') return 'Verified'
  if (state === 'not_required') return 'Not required'
  if (state === 'blocked') return 'Blocked'
  return 'Unavailable'
}

function MethodCard({ layerKey, riskResult, onOpen }) {
  const meta = LAYER_META[layerKey]
  const state = methodState(layerKey, riskResult)
  if (state !== 'current' && state !== 'passed') return null
  const isCurrent = state === 'current'
  const color = isCurrent ? '#60BB46' : state === 'passed' ? '#16a34a' : '#9ca3af'

  return (
    <button
      type="button"
      disabled={!isCurrent}
      onClick={onOpen}
      className="w-full text-left rounded-xl p-4 flex items-center gap-3 transition-all duration-200"
      style={{
        border: isCurrent ? '1.5px solid #60BB46' : '1px solid #e5e7eb',
        backgroundColor: isCurrent ? '#f0fdf4' : '#ffffff',
        opacity: state === 'locked' ? 0.76 : 1,
      }}
    >
      <div className="w-11 h-11 rounded-full flex items-center justify-center flex-shrink-0"
        style={{ backgroundColor: isCurrent ? '#dcfce7' : '#f3f4f6' }}>
        <LayerIcon type={meta.icon} color={color} />
      </div>
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 mb-1">
          <h3 className="text-[14px] font-semibold truncate" style={{ color: '#111827' }}>{meta.label}</h3>
          <span className="text-[11px] px-2 py-0.5 rounded-full whitespace-nowrap"
            style={{
              color: isCurrent ? '#15803d' : state === 'passed' ? '#166534' : '#6b7280',
              backgroundColor: isCurrent || state === 'passed' ? '#dcfce7' : '#f3f4f6',
            }}>
            {statusText(state)}
          </span>
        </div>
        <p className="text-[12px] leading-relaxed" style={{ color: '#6b7280' }}>{meta.detail}</p>
      </div>
      {isCurrent && <ChevronRightIcon size={18} style={{ color: '#60BB46', flexShrink: 0 }} />}
    </button>
  )
}

function ChoiceButton({ icon, title, detail, active, onClick }) {
  return (
    <button
      type="button"
      onClick={onClick}
      className="w-full text-left rounded-xl p-4 flex items-center gap-3 transition-all duration-200 active:scale-[0.99]"
      style={{
        border: active ? '1.5px solid #60BB46' : '1px solid #e5e7eb',
        backgroundColor: active ? '#f0fdf4' : '#ffffff',
      }}
    >
      <div className="w-11 h-11 rounded-full flex items-center justify-center flex-shrink-0"
        style={{ backgroundColor: active ? '#dcfce7' : '#f3f4f6', color: active ? '#16a34a' : '#374151' }}>
        {icon}
      </div>
      <div className="flex-1 min-w-0">
        <h3 className="text-[14px] font-semibold mb-1" style={{ color: '#111827' }}>{title}</h3>
        <p className="text-[12px] leading-relaxed" style={{ color: '#6b7280' }}>{detail}</p>
      </div>
      <ChevronRightIcon size={18} style={{ color: active ? '#60BB46' : '#9ca3af', flexShrink: 0 }} />
    </button>
  )
}

function InfoBanner({ title, text }) {
  return (
    <div className="rounded-2xl px-4 py-4 flex items-center gap-3"
      style={{ background: 'linear-gradient(135deg, #f0fdf4 0%, #f8fafc 100%)', border: '1px solid #e5e7eb' }}>
      <div className="w-11 h-11 rounded-xl flex items-center justify-center flex-shrink-0"
        style={{ backgroundColor: '#dcfce7', color: '#16a34a' }}>
        <ShieldCheckIcon size={24} />
      </div>
      <div>
        <p className="text-[14px] font-bold" style={{ color: '#111827' }}>{title}</p>
        <p className="text-[12px] leading-relaxed mt-0.5" style={{ color: '#6b7280' }}>{text}</p>
      </div>
    </div>
  )
}

function SecurityNotice() {
  return (
    <div className="rounded-xl p-4 mb-4" style={{ backgroundColor: '#f8fafc', border: '1px solid #e5e7eb' }}>
      <div className="flex items-start gap-3">
        <ShieldCheckIcon size={20} style={{ color: '#16a34a', flexShrink: 0, marginTop: 1 }} />
        <div>
          <p className="text-[13px] font-semibold" style={{ color: '#111827' }}>Secure verification</p>
          <p className="text-[12px] leading-relaxed mt-1" style={{ color: '#6b7280' }}>
            Complete the required step to continue resetting your MPIN.
          </p>
        </div>
      </div>
    </div>
  )
}

export default function ForgotMpin() {
  const navigate = useNavigate()

  const [step, setStep] = useState(S.PHONE)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [analysisText, setAnalysisText] = useState('Please wait while we prepare the next step.')

  const [phone, setPhone] = useState('')
  const [sessionToken, setSessionToken] = useState('')
  const [riskResult, setRiskResult] = useState(null)
  const [answer, setAnswer] = useState('')
  const [otp, setOtp] = useState('')
  const [newMpin, setNewMpin] = useState('')
  const [confirmMpin, setConfirmMpin] = useState('')
  const [identityFile, setIdentityFile] = useState(null)
  const [identityRoute, setIdentityRoute] = useState(IDENTITY_ROUTES.CITIZENSHIP)
  const [alternativesFrom, setAlternativesFrom] = useState(null)

  const currentStep = riskResult?.current_step

  const err = (e) => setError(typeof e === 'string' ? e : e?.message || 'Something went wrong')
  const go = (s) => { setError(''); setStep(s) }

  const alternativeOptions = useMemo(() => {
    if (alternativesFrom === S.LAYER1) {
      return ['device', 'identity']
    }
    if (alternativesFrom === S.LAYER2) {
      return ['identity']
    }
    return []
  }, [alternativesFrom])

  function showAlternatives(fromStep) {
    setAlternativesFrom(fromStep)
    go(S.METHODS)
  }

  function handleBack() {
    if (step === S.PHONE) navigate('/login')
    else if (step === S.METHODS) go(stepForBackendStep(currentStep))
    else if (step === S.OTP_VERIFY) go(S.OTP_SEND)
    else navigate('/login')
  }

  async function runRiskEvaluation(token, eventName) {
    setAnalysisText('Please wait while we prepare the next step.')
    setStep(S.ANALYSING)
    const resRisk = await apiRiskEvaluate({
      session_token: token,
      device_id: deviceId(),
      app_version: '1.0.0',
      os_version: osVersion(),
      location_city: null,
      location_country: null,
      sim_carrier: null,
      failed_mpin_attempts: 0,
      behavior_flags: collectBrowserSignals(eventName, riskResult),
    })
    setRiskResult(resRisk)
    if (resRisk.current_step === 'blocked') {
      setStep(S.BLOCKED)
      return resRisk
    }
    setAlternativesFrom(null)
    if (resRisk.current_step === 'otp_verification') {
      setAnalysisText('Sending verification code.')
      await apiSendOtp({ session_token: token })
      setStep(S.OTP_VERIFY)
      return resRisk
    }
    setStep(stepForBackendStep(resRisk.current_step))
    return resRisk
  }

  async function handleStart() {
    const mobile = phone.trim()
    if (!mobile) { err('Enter your mobile number'); return }
    setLoading(true)
    setError('')
    try {
      const resStart = await apiRecoveryStart({ phone_number: mobile })
      setSessionToken(resStart.session_token)
      setAnalysisText('Please wait while we verify your account.')
      await runRiskEvaluation(resStart.session_token, 'phone_submitted')
    } catch (e) {
      setStep(S.PHONE)
      err(e)
    } finally {
      setLoading(false)
    }
  }

  async function handleLayer1() {
    if (!answer.trim()) { err('Please enter your answer'); return }
    setLoading(true)
    setError('')
    try {
      const res = await apiVerifyLayer1({ session_token: sessionToken, answer: answer.trim() })
      if (!res.success) { err(res.message || 'Incorrect answer'); return }
      await runRiskEvaluation(sessionToken, 'layer_1_kyc_passed')
    } catch (e) { err(e) }
    finally { setLoading(false) }
  }

  async function handleLayer2(devicePassed) {
    setLoading(true)
    setError('')
    try {
      let res
      if (devicePassed === false) {
        res = await apiVerifyLayer2({
          session_token: sessionToken,
          device_credential_passed: false,
        })
      } else {
        const challenge = await apiBeginLayer2({ session_token: sessionToken })
        const proof = await createDeviceCredentialProof(challenge, phone)
        res = await apiVerifyLayer2({
          session_token: sessionToken,
          ...proof,
        })
      }
      if (!res.success) { err(res.message || 'Device check failed'); return }
      await runRiskEvaluation(sessionToken, 'layer_2_device_passed')
    } catch (e) {
      if (e?.name === 'NotAllowedError') err('Device verification was cancelled or unavailable.')
      else err(e)
    }
    finally { setLoading(false) }
  }

  async function handleLayer3() {
    if (!identityFile) { err('Choose a selfie or citizenship image first'); return }
    setLoading(true)
    setError('')
    try {
      const route = identityRoute
      const res = await apiVerifyLayer3({
        session_token: sessionToken,
        route,
        status: 'uploaded',
        file_name: identityFile.name,
        file_size: identityFile.size,
        mime_type: identityFile.type,
        file_sha256: await sha256Hex(identityFile),
      })
      if (!res.success) { err(res.message || 'Identity verification failed'); return }
      await runRiskEvaluation(sessionToken, 'layer_3_identity_passed')
    } catch (e) { err(e) }
    finally { setLoading(false) }
  }

  async function handleSendOtp() {
    setLoading(true)
    setError('')
    try {
      await apiSendOtp({ session_token: sessionToken })
      go(S.OTP_VERIFY)
    } catch (e) { err(e) }
    finally { setLoading(false) }
  }

  function updateOtpAt(index, value) {
    const digit = value.replace(/\D/g, '').slice(-1)
    const next = otp.padEnd(6, ' ').split('')
    next[index] = digit || ' '
    const joined = next.join('').replace(/\s/g, '')
    setOtp(joined)
    if (digit && index < 5) {
      document.getElementById(`otp-${index + 1}`)?.focus()
    }
  }

  function handleOtpPaste(e) {
    const pasted = e.clipboardData.getData('text').replace(/\D/g, '').slice(0, 6)
    if (!pasted) return
    e.preventDefault()
    setOtp(pasted)
    document.getElementById(`otp-${Math.min(pasted.length, 6) - 1}`)?.focus()
  }

  async function handleVerifyOtp() {
    if (!otp.trim()) { err('Enter the OTP'); return }
    setLoading(true)
    setError('')
    try {
      const res = await apiVerifyOtp({ session_token: sessionToken, otp: otp.trim() })
      if (res.success) go(S.SET_MPIN)
      else err(res.message || 'Incorrect OTP')
    } catch (e) { err(e) }
    finally { setLoading(false) }
  }

  async function handleSetMpin() {
    if (!/^\d{4}(\d{2})?$/.test(newMpin)) { err('MPIN must be 4 or 6 digits'); return }
    if (newMpin !== confirmMpin) { err('MPINs do not match'); return }
    setLoading(true)
    setError('')
    try {
      await apiSetNewMpin({ session_token: sessionToken, new_mpin: newMpin })
      go(S.SUCCESS)
    } catch (e) { err(e) }
    finally { setLoading(false) }
  }

  return (
    <div className="flex flex-col min-h-screen min-h-dvh bg-white">
      <header className="flex items-center justify-between px-4 pt-3 pb-2">
        <div className="flex items-center gap-1">
          <button
            onClick={handleBack}
            className="flex items-center justify-center cursor-pointer p-2 -ml-3 rounded-full bg-transparent border-none hover:bg-gray-100 transition-colors"
            aria-label="Back"
          >
            <ArrowLeftIcon size={22} style={{ color: '#374151' }} />
          </button>
          <img src={esewaLogo} alt="eSewa" className="h-9 w-auto object-contain" />
        </div>
        <div className="flex items-center gap-1">
          <GlobeIcon size={18} style={{ color: '#111827' }} />
          <span className="text-sm font-medium" style={{ color: '#111827' }}>English</span>
          <ChevronDownIcon size={16} style={{ color: '#111827' }} />
        </div>
      </header>

      <main className="flex-1 px-4 sm:px-5 pb-10 flex flex-col max-w-md mx-auto w-full">
        {step === S.PHONE && (
          <div>
            <div className="flex justify-center mt-2 mb-6">
              <img src={illustration3} alt="Security Illustration" className="w-full max-w-[320px] object-contain" />
            </div>

            <h1 className="text-[26px] font-bold mb-1" style={{ color: '#111827' }}>Forgot MPIN?</h1>
            <p className="text-[15px] font-medium mb-3" style={{ color: '#60BB46' }}>
              Do not worry. We will help you reset it securely.
            </p>
            <p className="text-[14px] leading-relaxed mb-6" style={{ color: '#6b7280' }}>
              Enter your registered mobile number. We will guide you through the required verification steps.
            </p>

            <label className="block text-[14px] font-medium mb-2" style={{ color: '#111827' }}>Mobile Number</label>
            <div className="flex w-full mb-4">
              <div className="flex items-center bg-white rounded-l-xl px-3 border border-[#e5e7eb] border-r-0 h-[52px]">
                <span className="text-[14px] font-semibold" style={{ color: '#111827' }}>NP</span>
                <ChevronDownIcon size={14} style={{ color: '#374151', marginLeft: 6 }} />
              </div>
              <div className="flex items-center bg-white px-3 border border-[#e5e7eb] border-l-0 border-r-0 h-[52px]">
                <span className="text-[15px] font-medium" style={{ color: '#111827' }}>+977</span>
              </div>
              <div className="flex-1 bg-white rounded-r-xl border border-[#e5e7eb] h-[52px] flex items-center px-3">
                <input
                  type="tel"
                  placeholder="Enter mobile number"
                  className="w-full bg-transparent border-none outline-none text-[15px] text-[#111827] placeholder-[#9ca3af]"
                  value={phone}
                  onChange={e => setPhone(e.target.value.replace(/[^\d+]/g, ''))}
                  onKeyDown={e => e.key === 'Enter' && handleStart()}
                />
              </div>
            </div>

            <div className="flex items-center gap-2 px-4 py-3 rounded-xl mb-6 bg-[#f0fdf4] border border-[#dcfce7]">
              <ShieldCheckIcon size={18} style={{ color: '#16a34a', flexShrink: 0 }} />
              <span className="text-[13px]" style={{ color: '#374151' }}>Please provide the mobile number registered with your eSewa account.</span>
            </div>

            <ErrMsg msg={error} />
            <Btn loading={loading} onClick={handleStart}>Continue</Btn>

            <button
              className="w-full flex items-center justify-center gap-2 py-3.5 rounded-xl font-medium text-sm cursor-pointer transition-all duration-200 hover:bg-gray-50 active:scale-[0.98] mt-6"
              style={{ backgroundColor: 'white', color: '#111827', border: '1px solid #e5e7eb' }}
            >
              <HeadsetIcon size={18} style={{ color: '#374151' }} />
              Need help? <span style={{ color: '#60BB46' }}>Contact Support</span>
            </button>
          </div>
        )}

        {step === S.ANALYSING && (
          <div className="flex flex-col items-center justify-center flex-1 min-h-[65vh] text-center">
            <div className="w-20 h-20 rounded-full flex items-center justify-center mb-5"
              style={{ backgroundColor: '#f0fdf4', border: '1px solid #dcfce7' }}>
              <Spinner />
            </div>
            <h2 className="text-xl font-bold mb-2" style={{ color: '#111827' }}>Verifying account</h2>
            <p className="text-sm leading-relaxed max-w-[300px]" style={{ color: '#6b7280' }}>{analysisText}</p>
          </div>
        )}

        {step === S.METHODS && (
          <div className="pt-4">
            <h1 className="text-[24px] font-bold mb-2" style={{ color: '#111827' }}>Try another way</h1>
            <p className="text-[14px] leading-relaxed mb-5" style={{ color: '#6b7280' }}>
              Choose another verification method to continue resetting your MPIN.
            </p>

            <div className="space-y-3 mb-5">
              {alternativeOptions.includes('device') && (
                <ChoiceButton
                  icon={<FingerprintIcon size={22} />}
                  title="Use device lock"
                  detail={devicePromptText()}
                  onClick={() => go(S.LAYER2)}
                />
              )}
              {alternativeOptions.includes('identity') && (
                <ChoiceButton
                  icon={<IdIcon size={22} />}
                  title="Use photo verification"
                  detail="Continue with citizenship photo or a live photo."
                  onClick={() => go(S.LAYER3)}
                />
              )}
            </div>

            <Btn outline onClick={() => go(stepForBackendStep(currentStep))}>Back</Btn>
            <ErrMsg msg={error} />
          </div>
        )}

        {step === S.BLOCKED && (
          <div className="flex flex-col items-center justify-center flex-1 min-h-[60vh] text-center">
            <div className="w-20 h-20 rounded-full flex items-center justify-center mb-5"
              style={{ backgroundColor: '#fef2f2', border: '2px solid #fecaca' }}>
              <ShieldLockIcon size={36} style={{ color: '#dc2626' }} />
            </div>
            <h2 className="text-xl font-bold mb-2" style={{ color: '#dc2626' }}>Manual review required</h2>
            <p className="text-sm mb-8" style={{ color: '#6b7280' }}>For your security, this recovery request needs help from support.</p>
            <Btn danger onClick={() => navigate('/login')}>Back to Login</Btn>
          </div>
        )}

        {step === S.LAYER1 && (
          <div className="-mx-4 sm:-mx-5">
            <div className="h-[265px] flex items-center justify-center overflow-hidden"
              style={{
                background: 'radial-gradient(circle at 50% 18%, rgba(96,187,70,0.28) 0%, rgba(220,252,231,0.92) 32%, rgba(245,255,245,0.98) 66%, rgba(210,244,205,1) 100%)',
              }}>
              <img src={illustration5} alt="" className="h-full w-[122%] max-w-none object-cover scale-[1.08]" />
            </div>
            <div className="px-4 sm:px-5 pt-7 pb-6 rounded-t-[32px] -mt-8 bg-white">
              <div className="flex items-center justify-center gap-3 mb-6">
                <span className="h-px w-16 bg-[#e5e7eb]" />
                <span className="px-5 py-2 rounded-full text-[15px] font-bold"
                  style={{ color: '#2f9b2f', background: 'linear-gradient(135deg, #edf9ed, #f8fff8)' }}>
                  Step 2 of 3
                </span>
                <span className="h-px w-16 bg-[#e5e7eb]" />
              </div>

              <h1 className="text-[27px] font-extrabold text-center mb-3 leading-tight" style={{ color: '#111827' }}>
                Answer your security question
              </h1>
              <p className="text-[15px] leading-relaxed mb-6 text-center max-w-[330px] mx-auto" style={{ color: '#6b7280' }}>
                This helps us confirm your identity before resetting your MPIN.
              </p>

              <div className="rounded-2xl px-4 py-4 mb-4 flex items-center gap-4"
                style={{ background: 'linear-gradient(135deg, #f2fbf2, #ffffff)', border: '1px solid #bbf7d0' }}>
                <div className="w-12 h-12 rounded-full flex items-center justify-center flex-shrink-0"
                  style={{ backgroundColor: '#dcfce7', color: '#43a93a' }}>
                  <QuestionIcon size={26} />
                </div>
                <p className="text-[17px] font-bold leading-relaxed" style={{ color: '#111827' }}>
                  {riskResult?.kyc_question || 'What city were you born in?'}
                </p>
              </div>

              <Field
                type="text"
                placeholder="Enter your answer"
                value={answer}
                onChange={e => setAnswer(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && handleLayer1()}
              />
              <ErrMsg msg={error} />
              <div className="mt-5 space-y-3">
                <Btn loading={loading} onClick={handleLayer1}>
                  Continue <ChevronRightIcon size={19} style={{ color: 'white' }} />
                </Btn>
                <Btn outline onClick={() => showAlternatives(S.LAYER1)}>Try another way</Btn>
              </div>

              <button
                type="button"
                className="w-full flex items-center justify-between px-4 py-4 rounded-xl mt-6"
                style={{ backgroundColor: 'white', color: '#111827', border: '1px solid #e5e7eb' }}
              >
                <span className="flex items-center gap-3 text-[14px] font-semibold">
                  <HeadsetIcon size={20} style={{ color: '#43a93a' }} />
                  Need help? <span style={{ color: '#43a93a' }}>Contact Support</span>
                </span>
                <ChevronRightIcon size={18} style={{ color: '#9ca3af' }} />
              </button>

              <div className="rounded-2xl px-4 py-4 mt-5 flex items-center gap-4"
                style={{ background: 'linear-gradient(135deg, #f0fdf4 0%, #f8fafc 100%)' }}>
                <div className="w-12 h-12 rounded-xl flex items-center justify-center flex-shrink-0"
                  style={{ backgroundColor: '#dcfce7', color: '#43a93a' }}>
                  <ShieldCheckIcon size={26} />
                </div>
                <div className="flex-1">
                  <p className="text-[14px] font-bold" style={{ color: '#111827' }}>Your information is protected</p>
                  <p className="text-[12px] leading-relaxed mt-1" style={{ color: '#6b7280' }}>
                    Your answers are encrypted and used only for verification.
                  </p>
                </div>
                <div className="w-10 h-10 rounded-full flex items-center justify-center"
                  style={{ backgroundColor: '#dcfce7', color: '#43a93a' }}>
                  <ShieldCheckIcon size={20} />
                </div>
              </div>
            </div>
          </div>
        )}

        {step === S.LAYER2 && (
          <div className="pt-4">
            <div className="w-12 h-12 rounded-full flex items-center justify-center mb-5"
              style={{ backgroundColor: '#f0fdf4', color: '#16a34a' }}>
              <FingerprintIcon size={25} />
            </div>
            <h1 className="text-[24px] font-bold mb-2" style={{ color: '#111827' }}>Use your device lock</h1>
            <p className="text-[14px] leading-relaxed mb-5" style={{ color: '#6b7280' }}>
              {devicePromptText()}
            </p>
            <div className="rounded-xl px-4 py-3 mb-5" style={{ backgroundColor: '#f8fafc', border: '1px solid #e5e7eb' }}>
              <p className="text-[12px] leading-relaxed" style={{ color: '#6b7280' }}>
                Your browser will open the normal device prompt. eSewa cannot see your fingerprint, face, or device PIN.
              </p>
            </div>
            <div className="space-y-3">
              <Btn loading={loading} onClick={() => handleLayer2(true)}>Continue</Btn>
              <Btn outline onClick={() => showAlternatives(S.LAYER2)}>Try another way</Btn>
            </div>
            <ErrMsg msg={error} />
          </div>
        )}

        {step === S.LAYER3 && (
          <div className="pt-4">
            <div className="w-12 h-12 rounded-full flex items-center justify-center mb-5"
              style={{ backgroundColor: '#f0fdf4', color: '#16a34a' }}>
              <IdIcon size={24} />
            </div>
            <h1 className="text-[24px] font-bold mb-2" style={{ color: '#111827' }}>Confirm with a photo</h1>
            <p className="text-[14px] leading-relaxed mb-5" style={{ color: '#6b7280' }}>
              Choose one option and upload a clear image to continue.
            </p>

            <div className="space-y-3 mb-5">
              <ChoiceButton
                icon={<IdIcon size={22} />}
                title="Citizenship photo"
                detail="Upload a clear photo of your citizenship document."
                active={identityRoute === IDENTITY_ROUTES.CITIZENSHIP}
                onClick={() => { setIdentityRoute(IDENTITY_ROUTES.CITIZENSHIP); setIdentityFile(null) }}
              />
              <ChoiceButton
                icon={<QuestionIcon size={22} />}
                title="Live photo"
                detail="Take or upload a clear face photo."
                active={identityRoute === IDENTITY_ROUTES.SELFIE}
                onClick={() => { setIdentityRoute(IDENTITY_ROUTES.SELFIE); setIdentityFile(null) }}
              />
            </div>

            <label className="rounded-2xl border-2 border-dashed flex flex-col items-center justify-center py-9 mb-5 cursor-pointer hover:opacity-80 transition-opacity"
              style={{ borderColor: '#bbf7d0', backgroundColor: '#f0fdf4' }}>
              <IdIcon size={42} style={{ color: '#16a34a', marginBottom: 12 }} />
              <p className="text-sm font-medium text-center px-4" style={{ color: '#166534' }}>
                {identityFile ? identityFile.name : identityRoute === IDENTITY_ROUTES.SELFIE ? 'Choose live photo' : 'Choose citizenship photo'}
              </p>
              <p className="text-xs mt-1" style={{ color: '#6b7280' }}>JPG, PNG, or WebP image</p>
              <input
                type="file"
                accept="image/*"
                capture={identityRoute === IDENTITY_ROUTES.SELFIE ? 'user' : undefined}
                className="hidden"
                onChange={(e) => setIdentityFile(e.target.files?.[0] || null)}
              />
            </label>

            <div className="space-y-3">
              <Btn loading={loading} onClick={handleLayer3}>Continue</Btn>
            </div>
            <ErrMsg msg={error} />
          </div>
        )}

        {step === S.OTP_SEND && (
          <div className="flex flex-col items-center justify-center flex-1 min-h-[65vh] text-center">
            <div className="w-20 h-20 rounded-full flex items-center justify-center mb-5"
              style={{ backgroundColor: '#f0fdf4', border: '1px solid #dcfce7' }}>
              <Spinner />
            </div>
            <h2 className="text-xl font-bold mb-2" style={{ color: '#111827' }}>Sending code</h2>
            <p className="text-sm leading-relaxed max-w-[300px]" style={{ color: '#6b7280' }}>Please wait while we send your verification code.</p>
          </div>
        )}

        {step === S.OTP_VERIFY && (
          <div className="pt-4">
            <InfoBanner
              title="Secure verification"
              text="Complete this step to continue resetting your MPIN."
            />

            <div className="h-[205px] flex justify-center items-end mt-4 mb-0 overflow-hidden"
              style={{
                background: 'radial-gradient(circle at 50% 52%, rgba(96,187,70,0.16) 0%, rgba(240,253,244,0.7) 34%, rgba(255,255,255,0) 70%)',
              }}>
              <img src={illustration4} alt="" className="h-[225px] w-auto object-contain scale-[1.04]" />
            </div>

            <h1 className="text-[26px] font-extrabold text-center mb-2 -mt-1" style={{ color: '#111827' }}>Enter the OTP</h1>
            <p className="text-[14px] leading-relaxed text-center mb-1" style={{ color: '#6b7280' }}>
              We've sent a 6-digit verification code to
            </p>
            <p className="text-[20px] font-extrabold text-center mb-7" style={{ color: '#2f9b2f' }}>{phone}</p>

            <div className="grid grid-cols-6 gap-2 sm:gap-3 mb-5" onPaste={handleOtpPaste}>
              {Array.from({ length: 6 }).map((_, index) => (
                <input
                  key={index}
                  id={`otp-${index}`}
                  type="text"
                  inputMode="numeric"
                  maxLength={1}
                  value={otp[index] || ''}
                  onChange={(e) => updateOtpAt(index, e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Backspace' && !otp[index] && index > 0) {
                      document.getElementById(`otp-${index - 1}`)?.focus()
                    }
                    if (e.key === 'Enter') handleVerifyOtp()
                  }}
                  className="h-[58px] rounded-xl text-center text-[24px] font-bold outline-none transition-all"
                  style={{
                    border: index === Math.min(otp.length, 5) ? '1.5px solid #43a93a' : '1px solid #d1d5db',
                    color: '#111827',
                    backgroundColor: '#ffffff',
                    boxShadow: index === Math.min(otp.length, 5) ? '0 0 0 4px rgba(67,169,58,0.08)' : 'none',
                  }}
                />
              ))}
            </div>

            <p className="text-center text-[13px] mb-6" style={{ color: '#6b7280' }}>
              Didn't receive code?{' '}
              <button
                type="button"
                className="font-bold"
                style={{ color: '#2f9b2f' }}
                onClick={handleSendOtp}
                disabled={loading}
              >
                Resend OTP
              </button>
            </p>

            <ErrMsg msg={error} />
            <div className="mt-4 flex flex-col gap-4">
              <Btn loading={loading} onClick={handleVerifyOtp} disabled={otp.length !== 6}>
                Verify & Continue <ChevronRightIcon size={19} style={{ color: 'white' }} />
              </Btn>

              <InfoBanner
                title="Your security is our priority"
                text="eSewa will never share your information."
              />
            </div>
          </div>
        )}

        {step === S.SET_MPIN && (
          <div className="pt-4">
            <h2 className="text-xl font-bold mb-1" style={{ color: '#111827' }}>Set New MPIN</h2>
            <p className="text-sm mb-5" style={{ color: '#6b7280' }}>Choose a 4 or 6 digit MPIN.</p>
            <div className="flex flex-col gap-3">
              <Field icon={LockIcon} type="password" placeholder="New MPIN" maxLength={6}
                value={newMpin} onChange={e => setNewMpin(e.target.value.replace(/\D/g, ''))} />
              <Field icon={LockIcon} type="password" placeholder="Confirm MPIN" maxLength={6}
                value={confirmMpin} onChange={e => setConfirmMpin(e.target.value.replace(/\D/g, ''))}
                onKeyDown={e => e.key === 'Enter' && handleSetMpin()} />
            </div>
            <ErrMsg msg={error} />
            <div className="mt-4"><Btn loading={loading} onClick={handleSetMpin}>Set New MPIN</Btn></div>
          </div>
        )}

        {step === S.SUCCESS && (
          <div className="flex flex-col items-center justify-center flex-1 min-h-[60vh] text-center">
            <div className="w-20 h-20 rounded-full flex items-center justify-center mb-5"
              style={{ background: 'linear-gradient(135deg, #60BB46, #2D8C3C)' }}>
              <ShieldCheckIcon size={36} style={{ color: 'white' }} />
            </div>
            <h2 className="text-2xl font-bold mb-2" style={{ color: '#111827' }}>MPIN reset</h2>
            <p className="text-sm mb-8" style={{ color: '#6b7280' }}>Your MPIN has been successfully reset.</p>
            <Btn onClick={() => navigate('/login')}>Go to Login</Btn>
          </div>
        )}
      </main>
    </div>
  )
}

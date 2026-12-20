import '@fontsource/noto-sans-devanagari/400.css'
import '@fontsource/noto-sans-bengali/400.css'
import '@fontsource/noto-sans-gujarati/400.css'
import '@fontsource/noto-sans-gurmukhi/400.css'
import '@fontsource/noto-sans-tamil/400.css'
import '@fontsource/noto-sans-telugu/400.css'
import '@fontsource/noto-sans-kannada/400.css'
import '@fontsource/noto-sans-malayalam/400.css'
import '@fontsource/noto-sans-oriya/400.css'
import '@fontsource/noto-sans-meetei-mayek/400.css'
import '@fontsource/noto-sans-ol-chiki/400.css'
import '@fontsource/noto-sans-arabic/400.css'
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import './App.css'
import App from './App.jsx'
import { LanguageProvider } from './i18n/LanguageProvider'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <LanguageProvider><App /></LanguageProvider>
  </StrictMode>,
)

import { createContext, useCallback, useContext, useEffect, useState } from 'react';
import languageDefinitions from './languages.json';

const resources = import.meta.glob(['./*.json', '!./languages.json'], { import: 'default' });
const translations = new Map();
export const languages = languageDefinitions;
const Context = createContext({ language: 'en', setLanguage: () => {}, t: value => value });
const supported = code => languages.some(item => item.code === code);
function initialLanguage() {
  try {
    const saved = localStorage.getItem('cvki-language');
    return supported(saved) ? saved : 'en';
  } catch {
    return 'en';
  }
}
export function LanguageProvider({ children }) {
  const [language, changeLanguage] = useState(initialLanguage);
  const [catalog, setCatalog] = useState({ code: 'en', messages: {} });
  const setLanguage = useCallback(code => {
    if (supported(code)) changeLanguage(code);
  }, []);
  useEffect(() => {
    let cancelled = false;
    document.documentElement.lang = language === 'mni' ? 'mni-Mtei' : language;
    document.documentElement.dir = ['ur', 'ks', 'sd'].includes(language) ? 'rtl' : 'ltr';
    try { localStorage.setItem('cvki-language', language); } catch { /* Browser storage unavailable. */ }
    if (language === 'en') return;
    async function load() {
      try {
        let messages = translations.get(language);
        if (!messages) {
          messages = await resources['./' + language + '.json']();
          translations.set(language, messages);
        }
        if (!cancelled) setCatalog({ code: language, messages });
      } catch {
        if (!cancelled) setCatalog({ code: language, messages: {} });
      }
    }
    load();
    return () => { cancelled = true; };
  }, [language]);
  const t = value => typeof value === 'string' && catalog.code === language
    ? catalog.messages[value] ?? catalog.messages[value.toLowerCase().replaceAll("_", " ")] ?? value : value;
  return <Context.Provider value={{ language, setLanguage, t }}>{children}</Context.Provider>;
}
export const useLanguage = () => useContext(Context);

import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { AppContext } from './AppContextValue';

export function AppProvider({ children }) {
  const { i18n } = useTranslation();
  const [lastChatResult, setLastChatResult] = useState(null);

  const changeLanguage = (lang) => {
    i18n.changeLanguage(lang);
    document.documentElement.lang = lang;
  };

  return (
    <AppContext.Provider
      value={{
        language: i18n.language,
        changeLanguage,
        lastChatResult,
        setLastChatResult,
      }}
    >
      {children}
    </AppContext.Provider>
  );
}

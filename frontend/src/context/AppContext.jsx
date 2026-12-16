import { useCallback, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { AppContext } from './AppContextValue';

function readStorage(key) {
  try {
    return window.sessionStorage.getItem(key) || '';
  } catch {
    return '';
  }
}

export function AppProvider({ children }) {
  const { i18n } = useTranslation();
  const [lastChatResult, setLastChatResult] = useState(null);
  const [adminToken, setAdminToken] = useState(() =>
    readStorage('sevamitra_admin_token')
  );
  const [adminUsername, setAdminUsername] = useState(() =>
    readStorage('sevamitra_admin_user')
  );

  const changeLanguage = (lang) => {
    i18n.changeLanguage(lang);
    document.documentElement.lang = lang;
  };

  const loginAdmin = useCallback((token, username = '') => {
    try {
      window.sessionStorage.setItem('sevamitra_admin_token', token);
      if (username) {
        window.sessionStorage.setItem('sevamitra_admin_user', username);
      }
    } catch {
      /* ignore storage errors */
    }
    setAdminToken(token);
    setAdminUsername(username || 'admin');
  }, []);

  const logoutAdmin = useCallback(() => {
    try {
      window.sessionStorage.removeItem('sevamitra_admin_token');
      window.sessionStorage.removeItem('sevamitra_admin_user');
    } catch {
      /* ignore storage errors */
    }
    setAdminToken('');
    setAdminUsername('');
  }, []);

  return (
    <AppContext.Provider
      value={{
        language: i18n.language,
        changeLanguage,
        lastChatResult,
        setLastChatResult,
        adminToken,
        adminUsername,
        loginAdmin,
        logoutAdmin,
      }}
    >
      {children}
    </AppContext.Provider>
  );
}

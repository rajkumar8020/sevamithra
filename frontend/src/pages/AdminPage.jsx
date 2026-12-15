import { useCallback, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import {
  adminCreatePermission,
  adminDeletePermission,
  adminDeleteScheme,
  adminListFeedback,
  adminListPermissions,
  adminListSchemes,
  adminLogin,
  adminSaveScheme,
  adminUpdateFeedback,
} from '../api/client';
import Button from '../components/Button';
import FormField from '../components/FormField';
import Notice from '../components/Notice';
import styles from './AdminPage.module.css';

export default function AdminPage() {
  const { t } = useTranslation();
  const [token, setToken] = useState(
    () => window.sessionStorage.getItem('sevamitra_admin_token') || ''
  );
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loggingIn, setLoggingIn] = useState(false);

  const [activeTab, setActiveTab] = useState('schemes');
  const [schemes, setSchemes] = useState([]);
  const [permissions, setPermissions] = useState([]);
  const [feedbackList, setFeedbackList] = useState([]);
  const [jsonInput, setJsonInput] = useState('');
  const [loadingData, setLoadingData] = useState(() =>
    Boolean(window.sessionStorage.getItem('sevamitra_admin_token'))
  );
  const [statusMsg, setStatusMsg] = useState('');
  const [errorMsg, setErrorMsg] = useState('');

  const loadAll = useCallback(
    async (authToken) => {
      if (!authToken) return;
      try {
        const [sList, pList, fList] = await Promise.all([
          adminListSchemes(authToken),
          adminListPermissions(authToken),
          adminListFeedback(authToken),
        ]);
        setSchemes(sList);
        setPermissions(pList);
        setFeedbackList(fList);
        setErrorMsg('');
      } catch {
        setErrorMsg(t('admin.error'));
      } finally {
        setLoadingData(false);
      }
    },
    [t]
  );

  useEffect(() => {
    if (!token) return undefined;
    let active = true;

    Promise.all([
      adminListSchemes(token),
      adminListPermissions(token),
      adminListFeedback(token),
    ])
      .then(([sList, pList, fList]) => {
        if (!active) return;
        setSchemes(sList);
        setPermissions(pList);
        setFeedbackList(fList);
        setErrorMsg('');
      })
      .catch(() => {
        if (active) setErrorMsg(t('admin.error'));
      })
      .finally(() => {
        if (active) setLoadingData(false);
      });

    return () => {
      active = false;
    };
  }, [token, t]);

  async function handleLogin(event) {
    event.preventDefault();
    setLoggingIn(true);
    setErrorMsg('');
    try {
      const resp = await adminLogin(username.trim(), password);
      window.sessionStorage.setItem('sevamitra_admin_token', resp.access_token);
      setLoadingData(true);
      setToken(resp.access_token);
      setPassword('');
    } catch {
      setErrorMsg(t('admin.loginError'));
    } finally {
      setLoggingIn(false);
    }
  }

  function handleLogout() {
    window.sessionStorage.removeItem('sevamitra_admin_token');
    setToken('');
    setSchemes([]);
    setPermissions([]);
    setFeedbackList([]);
  }

  async function handleAddScheme(event) {
    event.preventDefault();
    setStatusMsg('');
    setErrorMsg('');
    try {
      const parsed = JSON.parse(jsonInput);
      await adminSaveScheme(token, parsed, true);
      setJsonInput('');
      setStatusMsg(t('admin.savedMsg'));
      await loadAll(token);
    } catch {
      setErrorMsg(t('admin.error'));
    }
  }

  async function handleDeleteScheme(schemeId) {
    setStatusMsg('');
    setErrorMsg('');
    try {
      await adminDeleteScheme(token, schemeId);
      setStatusMsg(t('admin.deletedMsg'));
      await loadAll(token);
    } catch {
      setErrorMsg(t('admin.error'));
    }
  }

  async function handleAddPermission(event) {
    event.preventDefault();
    setStatusMsg('');
    setErrorMsg('');
    try {
      const parsed = JSON.parse(jsonInput);
      await adminCreatePermission(token, parsed);
      setJsonInput('');
      setStatusMsg(t('admin.savedMsg'));
      await loadAll(token);
    } catch {
      setErrorMsg(t('admin.error'));
    }
  }

  async function handleDeletePermission(permId) {
    setStatusMsg('');
    setErrorMsg('');
    try {
      await adminDeletePermission(token, permId);
      setStatusMsg(t('admin.deletedMsg'));
      await loadAll(token);
    } catch {
      setErrorMsg(t('admin.error'));
    }
  }

  async function handleFeedbackStatus(itemId, nextStatus) {
    setStatusMsg('');
    setErrorMsg('');
    try {
      await adminUpdateFeedback(token, itemId, { status: nextStatus });
      setStatusMsg(t('admin.savedMsg'));
      await loadAll(token);
    } catch {
      setErrorMsg(t('admin.error'));
    }
  }

  if (!token) {
    return (
      <div className={styles.loginWrap}>
        <section className={styles.card} aria-labelledby="admin-login-title">
          <h1 id="admin-login-title" className={styles.title}>
            {t('admin.title')}
          </h1>
          <p className={styles.subtitle}>{t('admin.loginSubtitle')}</p>

          <form className={styles.form} onSubmit={handleLogin}>
            <FormField
              id="admin-username"
              label={t('admin.usernameLabel')}
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
            />

            <FormField
              id="admin-password"
              label={t('admin.passwordLabel')}
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />

            {errorMsg && (
              <Notice variant="warm" icon="alert" role="alert">
                {errorMsg}
              </Notice>
            )}

            <div>
              <Button type="submit" variant="primary" disabled={loggingIn}>
                {loggingIn ? t('admin.loggingInButton') : t('admin.loginButton')}
              </Button>
            </div>
          </form>
        </section>
      </div>
    );
  }

  return (
    <div className={styles.container}>
      <section className={styles.card}>
        <div className={styles.headerRow}>
          <h1 className={styles.title}>{t('admin.title')}</h1>
          <Button variant="warmDanger" onClick={handleLogout}>
            {t('admin.logoutButton')}
          </Button>
        </div>

        <div className={styles.tabs}>
          <button
            type="button"
            className={
              activeTab === 'schemes'
                ? `${styles.tabBtn} ${styles.tabBtnActive}`
                : styles.tabBtn
            }
            onClick={() => setActiveTab('schemes')}
          >
            {t('admin.tabs.schemes')} ({schemes.length})
          </button>
          <button
            type="button"
            className={
              activeTab === 'permissions'
                ? `${styles.tabBtn} ${styles.tabBtnActive}`
                : styles.tabBtn
            }
            onClick={() => setActiveTab('permissions')}
          >
            {t('admin.tabs.permissions')} ({permissions.length})
          </button>
          <button
            type="button"
            className={
              activeTab === 'feedback'
                ? `${styles.tabBtn} ${styles.tabBtnActive}`
                : styles.tabBtn
            }
            onClick={() => setActiveTab('feedback')}
          >
            {t('admin.tabs.feedback')} ({feedbackList.length})
          </button>
        </div>
      </section>

      {statusMsg && (
        <Notice variant="success" icon="check" role="status">
          {statusMsg}
        </Notice>
      )}
      {errorMsg && (
        <Notice variant="warm" icon="alert" role="alert">
          {errorMsg}
        </Notice>
      )}

      {loadingData ? (
        <section className={styles.card}>
          <p style={{ margin: 0 }}>{t('admin.loading')}</p>
        </section>
      ) : activeTab === 'schemes' ? (
        <section className={styles.card}>
          <form className={styles.form} onSubmit={handleAddScheme}>
            <FormField
              id="admin-scheme-json"
              as="textarea"
              label={t('admin.createSchemeButton')}
              className={styles.jsonInput}
              placeholder={t('admin.jsonPlaceholder')}
              value={jsonInput}
              onChange={(e) => setJsonInput(e.target.value)}
            />
            <div>
              <Button type="submit" variant="primary">
                {t('admin.createSchemeButton')}
              </Button>
            </div>
          </form>

          {schemes.map((scheme) => (
            <div key={scheme.id} className={styles.rowCard}>
              <div className={styles.rowTop}>
                <strong>{scheme.name}</strong>
                <Button
                  variant="warmDanger"
                  onClick={() => handleDeleteScheme(scheme.id)}
                >
                  {t('admin.deleteButton')}
                </Button>
              </div>
              <span className={styles.meta}>
                {scheme.id} | {scheme.category} | {scheme.last_verified}
              </span>
            </div>
          ))}
        </section>
      ) : activeTab === 'permissions' ? (
        <section className={styles.card}>
          <form className={styles.form} onSubmit={handleAddPermission}>
            <FormField
              id="admin-permission-json"
              as="textarea"
              label={t('admin.createPermissionButton')}
              className={styles.jsonInput}
              placeholder={t('admin.jsonPlaceholder')}
              value={jsonInput}
              onChange={(e) => setJsonInput(e.target.value)}
            />
            <div>
              <Button type="submit" variant="primary">
                {t('admin.createPermissionButton')}
              </Button>
            </div>
          </form>

          {permissions.map((perm) => (
            <div key={perm.id} className={styles.rowCard}>
              <div className={styles.rowTop}>
                <strong>{perm.name}</strong>
                <Button
                  variant="warmDanger"
                  onClick={() => handleDeletePermission(perm.id)}
                >
                  {t('admin.deleteButton')}
                </Button>
              </div>
              <span className={styles.meta}>
                {perm.id} | {perm.issuing_authority}
              </span>
            </div>
          ))}
        </section>
      ) : (
        <section className={styles.card}>
          {feedbackList.length === 0 ? (
            <p style={{ margin: 0 }}>{t('admin.feedbackEmpty')}</p>
          ) : (
            feedbackList.map((item) => (
              <div key={item.id} className={styles.rowCard}>
                <div className={styles.rowTop}>
                  <strong>
                    #{item.id} ({item.category})
                  </strong>
                  <select
                    aria-label={`Feedback ${item.id} status`}
                    className={styles.select}
                    value={item.status}
                    onChange={(e) => handleFeedbackStatus(item.id, e.target.value)}
                  >
                    <option value="open">{t('admin.statusOptions.open')}</option>
                    <option value="in_review">
                      {t('admin.statusOptions.in_review')}
                    </option>
                    <option value="resolved">
                      {t('admin.statusOptions.resolved')}
                    </option>
                  </select>
                </div>
                <p style={{ margin: 0 }}>{item.message}</p>
              </div>
            ))
          )}
        </section>
      )}
    </div>
  );
}

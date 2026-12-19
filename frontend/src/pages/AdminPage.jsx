import { useCallback, useEffect, useRef, useState } from 'react';
import { useTranslation } from 'react-i18next';
import {
  adminCreatePermission,
  adminDeletePermission,
  adminDeleteScheme,
  adminForgotPassword,
  adminGetAccount,
  adminListFeedback,
  adminListPermissions,
  adminListSchemes,
  adminLogin,
  adminSaveScheme,
  adminSetup,
  adminSetupStatus,
  adminUpdateAccountEmail,
  adminUpdateFeedback,
} from '../api/client';
import Button from '../components/Button';
import FormField from '../components/FormField';
import Icon from '../components/Icon';
import Notice from '../components/Notice';
import PasswordField from '../components/ui/PasswordField';
import PasswordStrength from '../components/ui/PasswordStrength';
import { evaluatePassword } from '../components/ui/passwordPolicy';
import { useAppContext } from '../hooks/useAppContext';
import {
  getLocalizedDeadline,
  getLocalizedSchemeName,
} from '../utils/schemeI18n';
import styles from './AdminPage.module.css';

export default function AdminPage() {
  const { t, i18n } = useTranslation();
  const { adminToken: token, loginAdmin, logoutAdmin } = useAppContext();

  const [view, setView] = useState(() => {
    try {
      const params = new URLSearchParams(window.location.search);
      return params.get('view') === 'forgot' ? 'forgot' : 'login';
    } catch {
      return 'login';
    }
  });
  const [needsSetup, setNeedsSetup] = useState(false);

  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loggingIn, setLoggingIn] = useState(false);

  const [forgotEmail, setForgotEmail] = useState('');
  const [sendingForgot, setSendingForgot] = useState(false);
  const [forgotResult, setForgotResult] = useState(null);
  const [forgotEmailError, setForgotEmailError] = useState('');

  const [accountInfo, setAccountInfo] = useState(null);
  const [accountNewEmail, setAccountNewEmail] = useState('');
  const [accountCurrentPass, setAccountCurrentPass] = useState('');
  const [updatingEmail, setUpdatingEmail] = useState(false);

  const [setupUsername, setSetupUsername] = useState('');
  const [setupEmail, setSetupEmail] = useState('');
  const [setupPassword, setSetupPassword] = useState('');
  const [setupConfirm, setSetupConfirm] = useState('');
  const [setupKey, setSetupKey] = useState('');
  const [settingUp, setSettingUp] = useState(false);
  const [setupErrors, setSetupErrors] = useState({});
  const [justCreatedAdmin, setJustCreatedAdmin] = useState(false);

  const setupPassRef = useRef(null);
  const setupConfirmRef = useRef(null);

  const [activeTab, setActiveTab] = useState('schemes');
  const [schemes, setSchemes] = useState([]);
  const [permissions, setPermissions] = useState([]);
  const [feedbackList, setFeedbackList] = useState([]);
  const [jsonInput, setJsonInput] = useState('');
  const [loadingData, setLoadingData] = useState(() => Boolean(token));
  const [statusMsg, setStatusMsg] = useState('');
  const [errorMsg, setErrorMsg] = useState('');

  useEffect(() => {
    if (token) return undefined;
    let active = true;
    adminSetupStatus()
      .then((res) => {
        if (!active) return;
        const needed = Boolean(res?.needs_setup);
        setNeedsSetup(needed);
        if (needed) {
          setView((prev) => (prev === 'forgot' ? 'forgot' : 'setup'));
        }
      })
      .catch(() => {
        /* Fallback to standard login if setup-status is unavailable */
      });
    return () => {
      active = false;
    };
  }, [token]);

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

    if (typeof adminGetAccount === 'function') {
      adminGetAccount(token)
        .then((acct) => {
          if (active && acct) setAccountInfo(acct);
        })
        .catch(() => {
          /* optional account fetch */
        });
    }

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
      setLoadingData(true);
      loginAdmin(resp.access_token, resp.username || username.trim());
      setPassword('');
    } catch (err) {
      if (err?.response?.status === 429) {
        const retrySec = Number(err.response?.headers?.['retry-after'] || 60);
        const mins = Math.max(1, Math.ceil(retrySec / 60));
        setErrorMsg(
          t('admin.rateLimited', {
            minutes: mins,
            defaultValue: `Too many attempts. Try again in ${mins} minutes.`,
          })
        );
      } else {
        setErrorMsg(
          t(
            'admin.incorrectCredentials',
            'Username or password is incorrect.'
          )
        );
      }
    } finally {
      setLoggingIn(false);
    }
  }

  async function handleForgotSubmit(event) {
    event.preventDefault();
    const cleaned = forgotEmail.trim();
    setErrorMsg('');
    setForgotEmailError('');
    setForgotResult(null);

    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(cleaned)) {
      setForgotEmailError(
        t('admin.invalidEmail', 'Enter a valid email address')
      );
      document.getElementById('forgot-email')?.focus();
      return;
    }

    setSendingForgot(true);
    try {
      const resp = await adminForgotPassword(cleaned);
      setForgotResult(resp);
    } catch (err) {
      const status = err?.response?.status;
      if (status === 404) {
        setForgotEmailError(
          t('admin.emailNotMatched', 'Email not matched')
        );
        document.getElementById('forgot-email')?.focus();
      } else if (status === 422) {
        setForgotEmailError(
          t('admin.invalidEmail', 'Enter a valid email address')
        );
        document.getElementById('forgot-email')?.focus();
      } else if (status === 429) {
        const retrySec = Number(err.response?.headers?.['retry-after'] || 60);
        const mins = Math.max(1, Math.ceil(retrySec / 60));
        setErrorMsg(
          t('admin.rateLimited', {
            minutes: mins,
            defaultValue: `Too many attempts. Try again in ${mins} minutes.`,
          })
        );
      } else {
        setErrorMsg(
          err?.response?.data?.detail ||
            t(
              'admin.forgotSmtpError',
              'Could not send the email. Please try again later.'
            )
        );
      }
    } finally {
      setSendingForgot(false);
    }
  }

  async function handleUpdateAccountEmail(event) {
    event.preventDefault();
    setStatusMsg('');
    setErrorMsg('');
    setUpdatingEmail(true);
    try {
      const updated = await adminUpdateAccountEmail(token, {
        current_password: accountCurrentPass,
        new_email: accountNewEmail.trim(),
      });
      setAccountInfo(updated);
      setAccountNewEmail('');
      setAccountCurrentPass('');
      setStatusMsg(t('admin.emailUpdatedMsg', 'Email address updated.'));
    } catch (err) {
      setErrorMsg(err?.response?.data?.detail || t('admin.error'));
    } finally {
      setUpdatingEmail(false);
    }
  }

  async function handleSetupSubmit(event) {
    event.preventDefault();
    const errs = {};
    if (!/^[a-zA-Z0-9_]{4,20}$/.test(setupUsername.trim())) {
      errs.username = t(
        'admin.usernameRulesError',
        'Use 4 to 20 characters (letters, numbers, or underscore).'
      );
    }
    if (!setupEmail.includes('@') || !setupEmail.includes('.')) {
      errs.email = t('admin.emailLabel', 'Email address');
    }
    const check = evaluatePassword(setupPassword);
    if (!check.hasLength || !check.hasLetter || !check.hasNumber) {
      errs.password = t('admin.ruleLength', 'At least 10 characters');
    }
    if (setupPassword !== setupConfirm) {
      errs.confirm = t('admin.passwordsMismatch', 'Passwords do not match.');
    }
    setSetupErrors(errs);

    if (errs.username) {
      document.getElementById('setup-username')?.focus();
      return;
    }
    if (errs.email) {
      document.getElementById('setup-email')?.focus();
      return;
    }
    if (errs.password) {
      setupPassRef.current?.focus();
      return;
    }
    if (errs.confirm) {
      setupConfirmRef.current?.focus();
      return;
    }

    setSettingUp(true);
    setErrorMsg('');
    try {
      const resp = await adminSetup({
        username: setupUsername.trim(),
        email: setupEmail.trim(),
        password: setupPassword,
        setup_key: setupKey.trim(),
      });
      setNeedsSetup(false);
      setJustCreatedAdmin(true);
      setStatusMsg(
        t(
          'admin.setupSuccess',
          'Administrator account created and signed in.'
        )
      );
      setLoadingData(true);
      loginAdmin(resp.access_token, resp.username || setupUsername.trim());
    } catch (err) {
      const detail = err?.response?.data?.detail || '';
      if (detail.toLowerCase().includes('disabled')) {
        setErrorMsg(
          t('admin.setupDisabled', 'Setup is disabled. Ask the system owner.')
        );
      } else if (err?.response?.status === 429) {
        const retrySec = Number(err.response?.headers?.['retry-after'] || 60);
        const mins = Math.max(1, Math.ceil(retrySec / 60));
        setErrorMsg(
          t('admin.rateLimited', {
            minutes: mins,
            defaultValue: `Too many attempts. Try again in ${mins} minutes.`,
          })
        );
      } else {
        setErrorMsg(detail || t('admin.error'));
      }
    } finally {
      setSettingUp(false);
    }
  }

  function handleLogout() {
    logoutAdmin();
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
      <div className={styles.authGrid}>
        <section className={styles.card} aria-labelledby="admin-login-title">
          {view === 'setup' && needsSetup ? (
            <>
              <h1 id="admin-login-title" className={styles.title}>
                {t('admin.setupTitle', 'Create the first admin account')}
              </h1>
              <p className={styles.subtitle}>
                {t(
                  'admin.setupSubtitle',
                  'No administrator account exists yet. Set up the primary console account to get started.'
                )}
              </p>

              <form
                className={styles.form}
                onSubmit={handleSetupSubmit}
                noValidate
              >
                <FormField
                  id="setup-username"
                  label={t('admin.usernameLabel')}
                  type="text"
                  autoComplete="username"
                  value={setupUsername}
                  onChange={(e) => setSetupUsername(e.target.value)}
                  helperText={t(
                    'admin.usernameRulesHelper',
                    '4 to 20 characters: letters, numbers, underscore'
                  )}
                  error={setupErrors.username}
                  required
                />

                <FormField
                  id="setup-email"
                  label={t('admin.emailLabel', 'Email address')}
                  type="email"
                  autoComplete="email"
                  value={setupEmail}
                  onChange={(e) => setSetupEmail(e.target.value)}
                  error={setupErrors.email}
                  required
                />

                <PasswordField
                  id="setup-password"
                  label={t('admin.passwordLabel')}
                  value={setupPassword}
                  onChange={(e) => setSetupPassword(e.target.value)}
                  error={setupErrors.password}
                  required
                  autoComplete="new-password"
                  inputRef={setupPassRef}
                />

                <PasswordStrength password={setupPassword} />

                <PasswordField
                  id="setup-confirm"
                  label={t('admin.confirmPasswordLabel', 'Confirm password')}
                  value={setupConfirm}
                  onChange={(e) => setSetupConfirm(e.target.value)}
                  matchStatus={
                    setupConfirm
                      ? setupPassword === setupConfirm
                        ? 'match'
                        : 'mismatch'
                      : undefined
                  }
                  error={setupErrors.confirm}
                  required
                  autoComplete="new-password"
                  inputRef={setupConfirmRef}
                />

                <FormField
                  id="setup-key"
                  label={t('admin.setupKeyLabel', 'Setup key')}
                  type="password"
                  autoComplete="off"
                  value={setupKey}
                  onChange={(e) => setSetupKey(e.target.value)}
                  helperText={
                    import.meta.env.DEV
                      ? t(
                          'admin.setupKeyDevHelper',
                          'Provided by the system owner. In development it is ADMIN_SETUP_KEY in .env. Not required in development.'
                        )
                      : t(
                          'admin.setupKeyProdHelper',
                          'Provided by the system owner. In development it is ADMIN_SETUP_KEY in .env.'
                        )
                  }
                />

                {errorMsg && (
                  <Notice variant="warm" icon="alert" role="alert">
                    {errorMsg}
                  </Notice>
                )}

                <div>
                  <Button type="submit" variant="primary" disabled={settingUp}>
                    {settingUp && <span className={styles.spinner} aria-hidden="true" />}
                    <span>
                      {settingUp
                        ? t('admin.creatingAdminButton', 'Creating account...')
                        : t('admin.createAdminButton', 'Create admin account')}
                    </span>
                  </Button>
                </div>

                <div className={styles.switchFooter}>
                  <span>
                    {t('admin.alreadyHaveAccount', 'Already have an account?')}
                  </span>
                  <button
                    type="button"
                    className={styles.linkBtn}
                    onClick={() => {
                      setErrorMsg('');
                      setView('login');
                    }}
                  >
                    {t('admin.signInLink', 'Sign in')}
                  </button>
                </div>
              </form>
            </>
          ) : view === 'forgot' ? (
            <>
              <h1 id="admin-login-title" className={styles.title}>
                {t('admin.forgotTitle', 'Reset your password')}
              </h1>
              <p className={styles.subtitle}>
                {t(
                  'admin.forgotSubtitle',
                  'Enter the email address associated with your administrator account.'
                )}
              </p>

              <form className={styles.form} onSubmit={handleForgotSubmit} noValidate>
                <FormField
                  id="forgot-email"
                  label={t('admin.emailLabel', 'Email address')}
                  type="email"
                  autoComplete="email"
                  value={forgotEmail}
                  onChange={(e) => setForgotEmail(e.target.value)}
                  error={forgotEmailError}
                  required
                />

                {forgotResult && (
                  <Notice variant="success" icon="check" role="status">
                    <div>
                      <p style={{ margin: 0, fontWeight: 600 }}>
                        {forgotResult.masked_email
                          ? t('admin.forgotSentMasked', {
                              email: forgotResult.masked_email,
                              defaultValue: `Reset link sent to ${forgotResult.masked_email}`,
                            })
                          : forgotResult.message ||
                            t(
                              'admin.forgotSuccess',
                              'If an account exists for that email, a reset link has been sent.'
                            )}
                      </p>
                      {forgotResult.delivery === 'console' && (
                        <p style={{ margin: '6px 0 0' }}>
                          {t(
                            'admin.forgotDevConsole',
                            'Email is not configured. Check the backend console for the link.'
                          )}
                        </p>
                      )}
                    </div>
                  </Notice>
                )}

                {errorMsg && (
                  <Notice variant="warm" icon="alert" role="alert">
                    {errorMsg}
                  </Notice>
                )}

                <div className={styles.actionsRow}>
                  <Button
                    type="submit"
                    variant="primary"
                    disabled={sendingForgot}
                  >
                    {sendingForgot && <span className={styles.spinner} aria-hidden="true" />}
                    <span>
                      {sendingForgot
                        ? t('admin.sendingResetButton', 'Sending...')
                        : t('admin.sendResetButton', 'Send reset link')}
                    </span>
                  </Button>
                  <button
                    type="button"
                    className={styles.linkBtn}
                    onClick={() => {
                      setErrorMsg('');
                      setForgotEmailError('');
                      setForgotResult(null);
                      setView('login');
                    }}
                  >
                    {t('admin.backToSignIn', 'Back to sign in')}
                  </button>
                </div>
              </form>
            </>
          ) : (
            <>
              <h1 id="admin-login-title" className={styles.title}>
                {t('admin.title')}
              </h1>
              <p className={styles.subtitle}>{t('admin.loginSubtitle')}</p>

              {needsSetup && (
                <Notice variant="warm" icon="info" role="status">
                  <div className={styles.noticeRow}>
                    <span>
                      {t('admin.noAdminNotice', 'No administrator exists yet.')}
                    </span>
                    <button
                      type="button"
                      className={styles.linkBtn}
                      onClick={() => {
                        setErrorMsg('');
                        setView('setup');
                      }}
                    >
                      {t(
                        'admin.createFirstAdminLink',
                        'Create the first admin account'
                      )}
                    </button>
                  </div>
                </Notice>
              )}

              <form className={styles.form} onSubmit={handleLogin}>
                <FormField
                  id="admin-username"
                  label={t('admin.usernameLabel')}
                  type="text"
                  autoComplete="username"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                />

                <PasswordField
                  id="admin-password"
                  label={t('admin.passwordLabel')}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  autoComplete="current-password"
                />

                <div className={styles.forgotRow}>
                  <button
                    type="button"
                    className={styles.linkBtn}
                    onClick={() => {
                      setErrorMsg('');
                      setForgotEmailError('');
                      setForgotResult(null);
                      setView('forgot');
                    }}
                  >
                    {t('admin.forgotLink', 'Forgot password?')}
                  </button>
                </div>

                {errorMsg && (
                  <Notice variant="warm" icon="alert" role="alert">
                    {errorMsg}
                  </Notice>
                )}

                <div>
                  <Button type="submit" variant="primary" disabled={loggingIn}>
                    {loggingIn && <span className={styles.spinner} aria-hidden="true" />}
                    <span>
                      {loggingIn
                        ? t('admin.loggingInButton')
                        : t('admin.loginButton')}
                    </span>
                  </Button>
                </div>

                {needsSetup && (
                  <div className={styles.switchFooter}>
                    <span>{t('admin.firstTimeHere', 'First time here?')}</span>
                    <button
                      type="button"
                      className={styles.linkBtn}
                      onClick={() => {
                        setErrorMsg('');
                        setView('setup');
                      }}
                    >
                      {t(
                        'admin.createFirstAdminLink',
                        'Create the first admin account'
                      )}
                    </button>
                  </div>
                )}
              </form>
            </>
          )}
        </section>

        <aside className={styles.infoCard}>
          <h2 className={styles.infoTitle}>
            {t('admin.consoleInfoTitle', 'What you can do in the console')}
          </h2>
          <ul className={styles.infoList}>
            <li>
              <Icon name="check" size={20} />
              <span>
                {t(
                  'admin.consoleInfo1',
                  'Manage schemes and verify sample or official scheme records'
                )}
              </span>
            </li>
            <li>
              <Icon name="check" size={20} />
              <span>
                {t(
                  'admin.consoleInfo2',
                  'Manage local rules, NOCs, and permissions'
                )}
              </span>
            </li>
            <li>
              <Icon name="check" size={20} />
              <span>
                {t(
                  'admin.consoleInfo3',
                  'Review and resolve citizen feedback'
                )}
              </span>
            </li>
          </ul>
        </aside>
      </div>
    );
  }

  if (justCreatedAdmin) {
    return (
      <div className={styles.authGrid}>
        <section className={styles.card} aria-labelledby="setup-success-title">
          <h1 id="setup-success-title" className={styles.title}>
            {t(
              'admin.setupSuccessTitle',
              'Admin account created. You are signed in'
            )}
          </h1>
          <Notice variant="success" icon="check" role="status">
            {t(
              'admin.setupSuccess',
              'Administrator account created and signed in.'
            )}
          </Notice>
          <div>
            <Button
              type="button"
              variant="primary"
              onClick={() => setJustCreatedAdmin(false)}
            >
              {t('admin.openConsoleButton', 'Open the console')}
            </Button>
          </div>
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
          <button
            type="button"
            className={
              activeTab === 'account'
                ? `${styles.tabBtn} ${styles.tabBtnActive}`
                : styles.tabBtn
            }
            onClick={() => setActiveTab('account')}
          >
            {t('admin.tabs.account', 'Account')}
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
                <strong>{getLocalizedSchemeName(scheme, i18n.language)}</strong>
                <Button
                  variant="warmDanger"
                  onClick={() => handleDeleteScheme(scheme.id)}
                >
                  {t('admin.deleteButton')}
                </Button>
              </div>
              <span className={styles.meta}>
                {scheme.id} | {scheme.category} | {scheme.last_verified}
                {scheme.deadlines
                  ? ` | ${t('scheme.lastDateLabel')} ${getLocalizedDeadline(scheme.deadlines, t)}`
                  : ''}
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
      ) : activeTab === 'account' ? (
        <section className={styles.card}>
          <h2 className={styles.infoTitle}>
            {t('admin.accountTitle', 'Administrator Account')}
          </h2>
          <p className={styles.meta}>
            <strong>{t('admin.currentEmailLabel', 'Saved email')}:</strong>{' '}
            {accountInfo?.email ||
              t('admin.noEmailSaved', 'No email address saved yet.')}
          </p>
          <form className={styles.form} onSubmit={handleUpdateAccountEmail}>
            <FormField
              id="account-new-email"
              label={t('admin.newEmailLabel', 'New email address')}
              type="email"
              autoComplete="email"
              value={accountNewEmail}
              onChange={(e) => setAccountNewEmail(e.target.value)}
              required
            />
            <PasswordField
              id="account-current-password"
              label={t('admin.currentPasswordLabel', 'Current password')}
              value={accountCurrentPass}
              onChange={(e) => setAccountCurrentPass(e.target.value)}
              autoComplete="current-password"
              required
            />
            <div>
              <Button
                type="submit"
                variant="primary"
                disabled={updatingEmail}
              >
                {t('admin.changeEmailButton', 'Change email')}
              </Button>
            </div>
          </form>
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

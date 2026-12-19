import { useEffect, useId, useRef, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Link } from 'react-router';
import { askHelpAssistant } from '../../api/client';
import Icon from '../Icon';
import styles from './HelpChatbot.module.css';

const QUICK_QUESTION_KEYS = [
  { key: 'qEligibility', fallback: 'Why does eligibility show Unknown?' },
  { key: 'qSearch', fallback: 'No scheme found while searching' },
  { key: 'qProfile', fallback: 'How to fill Profile for Action Plan?' },
  { key: 'qApply', fallback: 'How to apply & check deadlines?' },
];

export default function HelpChatbot() {
  const { t, i18n } = useTranslation();
  const titleId = useId();
  const inputId = useId();
  const listEndRef = useRef(null);
  const nextIdRef = useRef(0);

  const [open, setOpen] = useState(false);
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const [messages, setMessages] = useState([]);

  useEffect(() => {
    if (open && listEndRef.current && typeof listEndRef.current.scrollIntoView === 'function') {
      listEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [open, messages]);

  useEffect(() => {
    if (!open) return undefined;
    function onKeyDown(e) {
      if (e.key === 'Escape') {
        setOpen(false);
      }
    }
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [open]);

  async function sendQuestion(rawText) {
    const text = (rawText || '').trim();
    if (!text || sending) return;

    nextIdRef.current += 1;
    const userMsg = { id: `u-${nextIdRef.current}`, role: 'user', text };
    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setSending(true);

    try {
      const res = await askHelpAssistant({
        message: text,
        language: (i18n.language || 'en').split('-')[0],
      });
      nextIdRef.current += 1;
      setMessages((prev) => [
        ...prev,
        {
          id: `b-${nextIdRef.current}`,
          role: 'bot',
          text: res.reply,
          suggestions: res.suggestions || [],
        },
      ]);
    } catch {
      nextIdRef.current += 1;
      setMessages((prev) => [
        ...prev,
        {
          id: `b-${nextIdRef.current}`,
          role: 'bot',
          text: t(
            'chatbot.errorFallback',
            'Unable to reach the help server right now. Check Search Schemes or complete your Profile for eligibility and Action Plan.'
          ),
          suggestions: [
            { label: t('nav.search', 'Search'), to: '/search' },
            { label: t('nav.onboarding', 'Profile'), to: '/onboarding' },
          ],
        },
      ]);
    } finally {
      setSending(false);
    }
  }

  function handleSubmit(event) {
    event.preventDefault();
    sendQuestion(input);
  }

  return (
    <div className={styles.root}>
      {open && (
        <section
          role="dialog"
          aria-labelledby={titleId}
          className={styles.panel}
        >
          <header className={styles.panelHeader}>
            <div className={styles.headerTitleWrap}>
              <Icon name="bot" size={32} />
              <h2 id={titleId} className={styles.panelTitle}>
                {t('chatbot.title', 'SevaMitra Help Assistant')}
              </h2>
            </div>
            <button
              type="button"
              className={styles.closeBtn}
              aria-label={t('chatbot.close', 'Close help chat')}
              onClick={() => setOpen(false)}
            >
              ×
            </button>
          </header>

          <div className={styles.messages} aria-live="polite">
            <div className={styles.botBubble}>
              {t(
                'chatbot.welcome',
                'How can I help you? Ask me about schemes, eligibility, required documents, filling your profile, or applying.'
              )}
            </div>

            {messages.map((msg) => (
              <div
                key={msg.id}
                className={
                  msg.role === 'user' ? styles.userBubble : styles.botBubble
                }
              >
                <div>{msg.text}</div>
                {msg.suggestions && msg.suggestions.length > 0 && (
                  <div className={styles.suggestions}>
                    {msg.suggestions.map((item) => (
                      <Link
                        key={`${msg.id}-${item.to}`}
                        to={item.to}
                        className={styles.suggestionLink}
                        onClick={() => setOpen(false)}
                      >
                        {item.label}
                      </Link>
                    ))}
                  </div>
                )}
              </div>
            ))}
            <div ref={listEndRef} />
          </div>

          <div className={styles.quickRow}>
            {QUICK_QUESTION_KEYS.map((q) => {
              const label = t(`chatbot.${q.key}`, q.fallback);
              return (
                <button
                  key={q.key}
                  type="button"
                  className={styles.quickBtn}
                  onClick={() => sendQuestion(label)}
                  disabled={sending}
                >
                  {label}
                </button>
              );
            })}
          </div>

          <form className={styles.inputForm} onSubmit={handleSubmit}>
            <label htmlFor={inputId} className="sr-only">
              {t('chatbot.inputLabel', 'Ask a help question')}
            </label>
            <input
              id={inputId}
              type="text"
              className={styles.textInput}
              placeholder={t(
                'chatbot.placeholder',
                'Ask about applying or finding schemes...'
              )}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              maxLength={500}
            />
            <button
              type="submit"
              className={styles.sendBtn}
              disabled={sending || !input.trim()}
            >
              {sending ? '...' : t('chatbot.send', 'Send')}
            </button>
          </form>
        </section>
      )}

      <div className={styles.launcherRow}>
        {!open && (
          <button
            type="button"
            className={styles.promptBubble}
            onClick={() => setOpen(true)}
          >
            {t('chatbot.greetingBubble', 'How can I help you?')}
          </button>
        )}
        <button
          type="button"
          className={styles.launcher}
          aria-expanded={open}
          aria-label={t('chatbot.openButton', 'Ask SevaMitra Help')}
          title={t('chatbot.openButton', 'Ask SevaMitra Help')}
          onClick={() => setOpen((prev) => !prev)}
        >
          <Icon name={open ? 'close' : 'bot'} size={56} />
        </button>
      </div>
    </div>
  );
}

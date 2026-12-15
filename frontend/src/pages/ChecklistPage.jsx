import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useSearchParams } from 'react-router';
import { fetchMultiChecklist, fetchSchemes } from '../api/client';
import { useAppContext } from '../hooks/useAppContext';
import { getOrCreateSessionId } from '../utils/session';
import styles from './ChecklistPage.module.css';

export default function ChecklistPage() {
  const { t } = useTranslation();
  const [searchParams] = useSearchParams();
  const { lastChatResult } = useAppContext();

  const [allSchemes, setAllSchemes] = useState([]);
  const [selectedIds, setSelectedIds] = useState(() => {
    const fromQuery = searchParams.get('schemes');
    if (fromQuery) {
      return fromQuery
        .split(',')
        .map((s) => s.trim())
        .filter(Boolean);
    }
    if (lastChatResult?.schemes?.length) {
      return lastChatResult.schemes.map((s) => s.id);
    }
    return [];
  });
  const [checklist, setChecklist] = useState(null);
  const [checkedDocs, setCheckedDocs] = useState({});
  const [loading, setLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState('');

  useEffect(() => {
    let active = true;
    fetchSchemes()
      .then((list) => {
        if (!active) return;
        setAllSchemes(list);
        setSelectedIds((prev) => {
          if (prev.length > 0) return prev;
          return list.length > 0 ? [list[0].id] : [];
        });
      })
      .catch(() => {
        if (active) setErrorMsg(t('checklist.error'));
      });

    return () => {
      active = false;
    };
  }, [t]);

  useEffect(() => {
    if (selectedIds.length === 0) {
      return undefined;
    }
    let active = true;

    fetchMultiChecklist({
      schemeIds: selectedIds,
      sessionId: getOrCreateSessionId(),
    })
      .then((data) => {
        if (!active) return;
        setChecklist(data);
        setErrorMsg('');
      })
      .catch(() => {
        if (active) setErrorMsg(t('checklist.error'));
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [selectedIds, t]);

  function toggleScheme(schemeId) {
    setSelectedIds((prev) => {
      const next = prev.includes(schemeId)
        ? prev.filter((id) => id !== schemeId)
        : [...prev, schemeId];
      if (next.length > 0) {
        setLoading(true);
      } else {
        setLoading(false);
      }
      return next;
    });
  }

  const visibleChecklist = selectedIds.length === 0 ? null : checklist;

  function toggleDoc(docName) {
    setCheckedDocs((prev) => ({
      ...prev,
      [docName]: !prev[docName],
    }));
  }

  function handleDownload() {
    if (!visibleChecklist) return;
    const lines = [
      'SevaMitra AI - Personalised Document Checklist (Advisory Only)',
      t('checklist.totalCount', { count: visibleChecklist.total_documents }),
      '',
    ];
    visibleChecklist.items.forEach((item, index) => {
      const mark = checkedDocs[item.document] ? '[x]' : '[ ]';
      lines.push(`${index + 1}. ${mark} ${item.document}`);
      lines.push(`    ${t('checklist.requiredFor')} ${item.required_by.join(', ')}`);
      if (item.note) {
        lines.push(`    Note: ${item.note}`);
      }
    });

    const blob = new Blob([lines.join('\n')], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = 'sevamitra-document-checklist.txt';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  }

  return (
    <div className={styles.container}>
      <section className={styles.card}>
        <div className={styles.headerRow}>
          <div>
            <h1 className={styles.title}>{t('checklist.title')}</h1>
            <p className={styles.subtitle}>{t('checklist.subtitle')}</p>
          </div>

          {visibleChecklist && visibleChecklist.items.length > 0 && (
            <button
              type="button"
              className={styles.downloadBtn}
              onClick={handleDownload}
            >
              {t('checklist.downloadButton')}
            </button>
          )}
        </div>
      </section>

      {allSchemes.length > 0 && (
        <section className={styles.card}>
          <h2>{t('checklist.schemeSelectorTitle')}</h2>
          <div className={styles.schemeSelector}>
            {allSchemes.map((scheme) => (
              <label key={scheme.id} className={styles.schemeOption}>
                <input
                  type="checkbox"
                  checked={selectedIds.includes(scheme.id)}
                  onChange={() => toggleScheme(scheme.id)}
                />
                <span>{scheme.name}</span>
              </label>
            ))}
          </div>
        </section>
      )}

      {errorMsg && (
        <div role="alert" className={styles.errorBox}>
          {errorMsg}
        </div>
      )}

      {loading ? (
        <div className={styles.card}>{t('checklist.loading')}</div>
      ) : selectedIds.length === 0 || !visibleChecklist ? (
        <div className={styles.card}>{t('checklist.empty')}</div>
      ) : (
        <section className={styles.card}>
          <p>
            <strong>
              {t('checklist.totalCount', { count: visibleChecklist.total_documents })}
            </strong>
          </p>
          <ul className={styles.docList}>
            {visibleChecklist.items.map((item) => (
              <li key={item.document} className={styles.docItem}>
                <label className={styles.docLabel}>
                  <input
                    type="checkbox"
                    aria-label={t('checklist.markReady', { doc: item.document })}
                    checked={Boolean(checkedDocs[item.document])}
                    onChange={() => toggleDoc(item.document)}
                  />
                  <span>{item.document}</span>
                </label>
                <p className={styles.docMeta}>
                  {t('checklist.requiredFor')} {item.required_by.join(', ')}
                </p>
                {item.note && <p className={styles.docNote}>{item.note}</p>}
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}

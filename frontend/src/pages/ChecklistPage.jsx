import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useSearchParams } from 'react-router';
import {
  downloadMultiChecklistPdf,
  fetchMultiChecklist,
  fetchSchemes,
  getChecklistPdfUrl,
} from '../api/client';
import Button from '../components/Button';
import Icon from '../components/Icon';
import Notice from '../components/Notice';
import { useAppContext } from '../hooks/useAppContext';
import { getOrCreateSessionId } from '../utils/session';
import {
  getLocalizedRequiredBy,
  getLocalizedSchemeName,
} from '../utils/schemeI18n';
import styles from './ChecklistPage.module.css';

export default function ChecklistPage() {
  const { t, i18n } = useTranslation();
  const [searchParams] = useSearchParams();
  const { lastChatResult } = useAppContext();

  const [allSchemes, setAllSchemes] = useState([]);
  const [filterText, setFilterText] = useState('');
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
  const [downloading, setDownloading] = useState(false);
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

  function toggleDoc(docName) {
    setCheckedDocs((prev) => ({
      ...prev,
      [docName]: !prev[docName],
    }));
  }

  const visibleChecklist = selectedIds.length === 0 ? null : checklist;
  const readyCount = visibleChecklist
    ? visibleChecklist.items.filter((item) => checkedDocs[item.document]).length
    : 0;

  async function handleDownload() {
    if (!visibleChecklist || downloading) return;
    setDownloading(true);
    setErrorMsg('');
    try {
      const checkedList = visibleChecklist.items
        .filter((item) => checkedDocs[item.document])
        .map((item) => item.document);
      const blob = await downloadMultiChecklistPdf({
        schemeIds: selectedIds,
        sessionId: getOrCreateSessionId(),
        language: i18n.language || 'en',
        checkedDocs: checkedList,
      });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = 'sevamitra-document-checklist.pdf';
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);
    } catch {
      setErrorMsg(t('checklist.error'));
    } finally {
      setDownloading(false);
    }
  }

  return (
    <div className={styles.container}>
      <section className={styles.card}>
        <h1 className={styles.title}>{t('checklist.title')}</h1>
        <p className={styles.subtitle}>{t('checklist.subtitle')}</p>
      </section>

      <div className={styles.layoutGrid}>
        <div className={styles.mainCol}>
          {allSchemes.length > 0 && (
            <section className={styles.card}>
              <h2 className={styles.subHeading}>
                <Icon name="book" size={22} />
                <span>{t('checklist.schemeSelectorTitle')}</span>
              </h2>
              <input
                type="search"
                className={styles.filterInput}
                aria-label={t('results.searchLabel', 'Search by keyword')}
                placeholder={t(
                  'results.searchPlaceholder',
                  'Filter schemes by name or topic...'
                )}
                value={filterText}
                onChange={(e) => setFilterText(e.target.value)}
              />
              <div className={styles.schemeSelector}>
                {[...allSchemes]
                  .sort((a, b) => {
                    const aSel = selectedIds.includes(a.id) ? 0 : 1;
                    const bSel = selectedIds.includes(b.id) ? 0 : 1;
                    return aSel - bSel;
                  })
                  .filter((scheme) => {
                    const q = filterText.trim().toLowerCase();
                    if (!q) return true;
                    return `${scheme.name} ${scheme.name_te || ''} ${scheme.name_hi || ''} ${scheme.category}`
                      .toLowerCase()
                      .includes(q);
                  })
                  .map((scheme) => (
                    <label key={scheme.id} className={styles.schemeOption}>
                      <input
                        type="checkbox"
                        checked={selectedIds.includes(scheme.id)}
                        onChange={() => toggleScheme(scheme.id)}
                      />
                      <span>{getLocalizedSchemeName(scheme, i18n.language)}</span>
                    </label>
                  ))}
              </div>
            </section>
          )}

          {errorMsg && (
            <Notice variant="warm" icon="alert" role="alert">
              {errorMsg}
            </Notice>
          )}

          {loading ? (
            <div className={styles.card}>
              <p style={{ margin: 0 }}>{t('checklist.loading')}</p>
            </div>
          ) : selectedIds.length === 0 || !visibleChecklist ? (
            <div className={styles.card}>
              <p style={{ margin: 0 }}>{t('checklist.empty')}</p>
            </div>
          ) : (
            <section className={styles.card}>
              <h2 className={styles.subHeading}>
                <Icon name="document" size={22} />
                <span>
                  {t('checklist.totalCount', {
                    count: visibleChecklist.total_documents,
                  })}
                </span>
              </h2>
              <ul className={styles.docList}>
                {visibleChecklist.items.map((item) => (
                  <li key={item.document} className={styles.docItem}>
                    <label className={styles.docLabel}>
                      <input
                        type="checkbox"
                        aria-label={t('checklist.markReady', {
                          doc: item.document,
                        })}
                        checked={Boolean(checkedDocs[item.document])}
                        onChange={() => toggleDoc(item.document)}
                      />
                      <span>{item.document}</span>
                    </label>
                    <p className={styles.docMeta}>
                      {t('checklist.requiredFor')}{' '}
                      {getLocalizedRequiredBy(
                        item,
                        i18n.language,
                        Object.fromEntries(allSchemes.map((s) => [s.id, s]))
                      ).join(', ')}
                    </p>
                    {item.note && <p className={styles.docNote}>{item.note}</p>}
                  </li>
                ))}
              </ul>
            </section>
          )}
        </div>

        <aside className={styles.stickyCol}>
          <section className={styles.summaryCard}>
            <h2 className={styles.subHeading}>{t('schemeDetail.summaryTitle')}</h2>
            {visibleChecklist && (
              <>
                <p style={{ margin: 0, fontWeight: 600 }}>
                  {t('checklist.readyProgress', {
                    ready: readyCount,
                    total: visibleChecklist.total_documents,
                  })}
                </p>
                {visibleChecklist.items.length > 0 && (
                  <>
                    <Button variant="primary" onClick={handleDownload} disabled={downloading}>
                      <Icon name="download" size={20} />
                      <span>{t('checklist.downloadButton')}</span>
                    </Button>

                    <Button
                      variant="secondary"
                      href={getChecklistPdfUrl({
                        schemeIds: selectedIds,
                        language: i18n.language || 'en',
                        checkedDocs: visibleChecklist.items
                          .filter((item) => checkedDocs[item.document])
                          .map((item) => item.document),
                        inline: true,
                      })}
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      <Icon name="document" size={20} />
                      <span>{t('checklist.viewButton', 'View Checklist')}</span>
                    </Button>
                  </>
                )}
              </>
            )}
            <Button variant="secondary" to="/action-plan">
              {t('nav.actionPlan')}
            </Button>
          </section>
        </aside>
      </div>
    </div>
  );
}

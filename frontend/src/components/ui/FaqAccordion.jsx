import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import Icon from '../Icon';
import styles from './FaqAccordion.module.css';

const FAQ_ITEMS = [
  {
    id: 'what',
    qKey: 'ui.faqWhatQ',
    qDefault: 'What does SevaMitra AI do?',
    aKey: 'ui.faqWhatA',
    aDefault:
      'SevaMitra AI helps citizens describe their need in plain language and view matching schemes, deterministic eligibility checklists, required documents, local permissions, and source-backed application steps.',
  },
  {
    id: 'free',
    qKey: 'ui.faqFreeQ',
    qDefault: 'Is this service free to use?',
    aKey: 'ui.faqFreeA',
    aDefault:
      'Yes. SevaMitra AI is an advisory guide and does not charge any fee to search schemes, check criteria, or download your document checklist and action plan.',
  },
  {
    id: 'submit',
    qKey: 'ui.faqSubmitQ',
    qDefault: 'Does SevaMitra AI submit applications on my behalf?',
    aKey: 'ui.faqSubmitA',
    aDefault:
      'No. The application is strictly advisory. It prepares your checklist and points you to the official source link so you can apply through the authorised government portal or office.',
  },
  {
    id: 'privacy',
    qKey: 'ui.faqPrivacyQ',
    qDefault: 'Is my personal data or ID number stored?',
    aKey: 'ui.faqPrivacyA',
    aDefault:
      'SevaMitra AI never collects or stores Aadhaar, PAN, bank account, or other ID numbers. Optional profile details are saved only with your explicit consent and can be deleted anytime.',
  },
  {
    id: 'languages',
    qKey: 'ui.faqLangQ',
    qDefault: 'Which languages are supported?',
    aKey: 'ui.faqLangA',
    aDefault:
      'You can switch between English, Telugu, and Hindi at any time using the language control in the header, and download your action plan PDF in the selected language.',
  },
];

export default function FaqAccordion() {
  const { t } = useTranslation();
  const [openId, setOpenId] = useState(FAQ_ITEMS[0].id);

  return (
    <section className={styles.band} aria-labelledby="faq-heading">
      <div className={styles.inner}>
        <div className={styles.header}>
          <p className="eyebrow">
            {t('ui.faqEyebrow', 'Common Questions')}
          </p>
          <h2 id="faq-heading" className={styles.heading}>
            {t('ui.faqTitle', 'Frequently asked questions')}
          </h2>
        </div>

        <div className={styles.list}>
          {FAQ_ITEMS.map((item) => {
            const isOpen = openId === item.id;
            const panelId = `faq-panel-${item.id}`;
            return (
              <div key={item.id} className={styles.item}>
                <button
                  type="button"
                  className={styles.trigger}
                  aria-expanded={isOpen}
                  aria-controls={panelId}
                  onClick={() => setOpenId(isOpen ? null : item.id)}
                >
                  <span className={styles.question}>
                    {t(item.qKey, item.qDefault)}
                  </span>
                  <Icon
                    name="chevronDown"
                    size={22}
                    className={
                      isOpen
                        ? `${styles.chevron} ${styles.chevronOpen}`
                        : styles.chevron
                    }
                  />
                </button>
                {isOpen && (
                  <div id={panelId} className={styles.panel}>
                    <p className={styles.answer}>
                      {t(item.aKey, item.aDefault)}
                    </p>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}

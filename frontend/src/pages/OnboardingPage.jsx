import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { deleteProfile, fetchProfile, saveProfile } from '../api/client';
import { getOrCreateSessionId } from '../utils/session';
import styles from './OnboardingPage.module.css';

const EMPTY_FORM = {
  occupation: '',
  age: '',
  gender: '',
  social_category: '',
  income_band: '',
  state: 'Telangana',
  district: '',
  mandal: '',
  crop_damaged: false,
  consent_given: false,
};

export default function OnboardingPage() {
  const { t } = useTranslation();
  const [form, setForm] = useState(EMPTY_FORM);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [statusMsg, setStatusMsg] = useState('');
  const [errorMsg, setErrorMsg] = useState('');

  useEffect(() => {
    let active = true;
    const sessionId = getOrCreateSessionId();

    fetchProfile(sessionId)
      .then((data) => {
        if (!active) return;
        setForm({
          occupation: data.occupation ?? '',
          age: data.age ?? '',
          gender: data.gender ?? '',
          social_category: data.social_category ?? '',
          income_band: data.income_band ?? '',
          state: data.state ?? 'Telangana',
          district: data.district ?? '',
          mandal: data.mandal ?? '',
          crop_damaged: Boolean(data.crop_damaged),
          consent_given: Boolean(data.consent_given),
        });
      })
      .catch(() => {
        // No saved profile yet; start with empty defaults.
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, []);

  function updateField(name, value) {
    setForm((prev) => ({ ...prev, [name]: value }));
  }

  async function handleSave(event) {
    event.preventDefault();
    setStatusMsg('');
    setErrorMsg('');

    if (!form.consent_given) {
      setErrorMsg(t('onboarding.consentRequired'));
      return;
    }

    setSaving(true);
    try {
      const payload = {
        occupation: form.occupation.trim() || null,
        age: form.age === '' ? null : Number(form.age),
        gender: form.gender || null,
        social_category: form.social_category || null,
        income_band: form.income_band || null,
        state: form.state.trim() || null,
        district: form.district.trim() || null,
        mandal: form.mandal.trim() || null,
        crop_damaged: form.crop_damaged,
        consent_given: form.consent_given,
      };
      await saveProfile(getOrCreateSessionId(), payload);
      setStatusMsg(t('onboarding.saveSuccess'));
    } catch {
      setErrorMsg(t('onboarding.error'));
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete() {
    setDeleting(true);
    setStatusMsg('');
    setErrorMsg('');
    try {
      await deleteProfile(getOrCreateSessionId());
      setForm(EMPTY_FORM);
      setStatusMsg(t('onboarding.deleteSuccess'));
    } catch {
      setErrorMsg(t('onboarding.error'));
    } finally {
      setDeleting(false);
    }
  }

  return (
    <section className={styles.container} aria-labelledby="onboarding-title">
      <h1 id="onboarding-title" className={styles.title}>
        {t('onboarding.title')}
      </h1>
      <p className={styles.subtitle}>{t('onboarding.subtitle')}</p>

      <div role="note" className={styles.privacyBanner}>
        {t('onboarding.privacyNote')}
      </div>

      {loading ? (
        <p>{t('onboarding.loading')}</p>
      ) : (
        <form className={styles.form} onSubmit={handleSave}>
          <div className={styles.grid}>
            <div className={styles.field}>
              <label htmlFor="profile-occupation" className={styles.label}>
                {t('onboarding.fields.occupation')}
              </label>
              <input
                id="profile-occupation"
                type="text"
                className={styles.input}
                placeholder={t('onboarding.fields.occupationPlaceholder')}
                value={form.occupation}
                onChange={(e) => updateField('occupation', e.target.value)}
              />
            </div>

            <div className={styles.field}>
              <label htmlFor="profile-age" className={styles.label}>
                {t('onboarding.fields.age')}
              </label>
              <input
                id="profile-age"
                type="number"
                min="0"
                max="120"
                className={styles.input}
                value={form.age}
                onChange={(e) => updateField('age', e.target.value)}
              />
            </div>

            <div className={styles.field}>
              <label htmlFor="profile-gender" className={styles.label}>
                {t('onboarding.fields.gender')}
              </label>
              <select
                id="profile-gender"
                className={styles.select}
                value={form.gender}
                onChange={(e) => updateField('gender', e.target.value)}
              >
                <option value="">{t('onboarding.options.select')}</option>
                <option value="female">{t('onboarding.options.gender.female')}</option>
                <option value="male">{t('onboarding.options.gender.male')}</option>
                <option value="other">{t('onboarding.options.gender.other')}</option>
              </select>
            </div>

            <div className={styles.field}>
              <label htmlFor="profile-social-category" className={styles.label}>
                {t('onboarding.fields.socialCategory')}
              </label>
              <select
                id="profile-social-category"
                className={styles.select}
                value={form.social_category}
                onChange={(e) => updateField('social_category', e.target.value)}
              >
                <option value="">{t('onboarding.options.select')}</option>
                <option value="general">{t('onboarding.options.socialCategory.general')}</option>
                <option value="obc">{t('onboarding.options.socialCategory.obc')}</option>
                <option value="bc">{t('onboarding.options.socialCategory.bc')}</option>
                <option value="sc">{t('onboarding.options.socialCategory.sc')}</option>
                <option value="st">{t('onboarding.options.socialCategory.st')}</option>
                <option value="ews">{t('onboarding.options.socialCategory.ews')}</option>
                <option value="other">{t('onboarding.options.socialCategory.other')}</option>
              </select>
            </div>

            <div className={styles.field}>
              <label htmlFor="profile-income-band" className={styles.label}>
                {t('onboarding.fields.incomeBand')}
              </label>
              <select
                id="profile-income-band"
                className={styles.select}
                value={form.income_band}
                onChange={(e) => updateField('income_band', e.target.value)}
              >
                <option value="">{t('onboarding.options.select')}</option>
                <option value="below_1l">{t('onboarding.options.incomeBand.below_1l')}</option>
                <option value="1l_to_2_5l">{t('onboarding.options.incomeBand.1l_to_2_5l')}</option>
                <option value="2_5l_to_8l">{t('onboarding.options.incomeBand.2_5l_to_8l')}</option>
                <option value="above_8l">{t('onboarding.options.incomeBand.above_8l')}</option>
              </select>
            </div>

            <div className={styles.field}>
              <label htmlFor="profile-state" className={styles.label}>
                {t('onboarding.fields.state')}
              </label>
              <input
                id="profile-state"
                type="text"
                className={styles.input}
                value={form.state}
                onChange={(e) => updateField('state', e.target.value)}
              />
            </div>

            <div className={styles.field}>
              <label htmlFor="profile-district" className={styles.label}>
                {t('onboarding.fields.district')}
              </label>
              <input
                id="profile-district"
                type="text"
                className={styles.input}
                placeholder={t('onboarding.fields.districtPlaceholder')}
                value={form.district}
                onChange={(e) => updateField('district', e.target.value)}
              />
            </div>

            <div className={styles.field}>
              <label htmlFor="profile-mandal" className={styles.label}>
                {t('onboarding.fields.mandal')}
              </label>
              <input
                id="profile-mandal"
                type="text"
                className={styles.input}
                placeholder={t('onboarding.fields.mandalPlaceholder')}
                value={form.mandal}
                onChange={(e) => updateField('mandal', e.target.value)}
              />
            </div>
          </div>

          <label className={styles.checkboxRow}>
            <input
              type="checkbox"
              checked={form.crop_damaged}
              onChange={(e) => updateField('crop_damaged', e.target.checked)}
            />
            <span>{t('onboarding.fields.cropDamaged')}</span>
          </label>

          <label className={styles.checkboxRow}>
            <input
              type="checkbox"
              checked={form.consent_given}
              onChange={(e) => updateField('consent_given', e.target.checked)}
            />
            <span>{t('onboarding.consentLabel')}</span>
          </label>

          {statusMsg && (
            <div role="status" className={styles.successBox}>
              {statusMsg}
            </div>
          )}

          {errorMsg && (
            <div role="alert" className={styles.errorBox}>
              {errorMsg}
            </div>
          )}

          <div className={styles.actions}>
            <button
              type="submit"
              className={styles.primaryBtn}
              disabled={saving}
            >
              {saving ? t('onboarding.savingButton') : t('onboarding.saveButton')}
            </button>
            <button
              type="button"
              className={styles.dangerBtn}
              onClick={handleDelete}
              disabled={deleting}
            >
              {deleting ? t('onboarding.deletingButton') : t('onboarding.deleteButton')}
            </button>
          </div>
        </form>
      )}
    </section>
  );
}

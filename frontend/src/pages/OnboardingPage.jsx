import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate, useSearchParams } from 'react-router';
import { deleteProfile, fetchProfile, saveProfile } from '../api/client';
import Button from '../components/Button';
import FormField from '../components/FormField';
import Icon from '../components/Icon';
import Notice from '../components/Notice';
import { normalizeIndianMobile } from '../utils/profile';
import { getOrCreateSessionId } from '../utils/session';
import styles from './OnboardingPage.module.css';

const EMPTY_FORM = {
  name: '',
  occupation: '',
  age: '',
  mobile_number: '',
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
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const rawReturnTo = searchParams.get('returnTo') || '';
  const safeReturnTo =
    rawReturnTo.startsWith('/') && !rawReturnTo.startsWith('//')
      ? rawReturnTo
      : '';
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
          name: data.name ?? '',
          occupation: data.occupation ?? '',
          age: data.age ?? '',
          mobile_number: data.mobile_number ?? '',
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
        // No saved profile yet; keep defaults.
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

    const cleanedMobile = form.mobile_number.trim()
      ? normalizeIndianMobile(form.mobile_number)
      : null;

    if (form.mobile_number.trim() && !cleanedMobile) {
      setErrorMsg(
        t('onboarding.invalidMobileError', 'Enter a valid 10-digit mobile number starting with 6-9.')
      );
      return;
    }

    if (
      safeReturnTo &&
      (!form.occupation.trim() || form.age === '' || !cleanedMobile || !form.state.trim())
    ) {
      setErrorMsg(t('onboarding.requiredFieldsError'));
      return;
    }

    setSaving(true);
    try {
      const payload = {
        name: form.name.trim() || null,
        occupation: form.occupation.trim() || null,
        age: form.age === '' ? null : Number(form.age),
        mobile_number: cleanedMobile,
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
      if (payload.name && payload.occupation && payload.age !== null && payload.mobile_number && payload.state && payload.consent_given) {
        localStorage.setItem('sevamitra_profile_name', payload.name);
      } else {
        localStorage.removeItem('sevamitra_profile_name');
      }
      window.dispatchEvent(new Event('profile-updated'));
      if (safeReturnTo) {
        navigate(safeReturnTo);
        return;
      }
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
      localStorage.removeItem('sevamitra_profile_name');
      window.dispatchEvent(new Event('profile-updated'));
      setStatusMsg(t('onboarding.deleteSuccess'));
    } catch {
      setErrorMsg(t('onboarding.error'));
    } finally {
      setDeleting(false);
    }
  }

  const step1Done = Boolean(form.occupation || form.age || form.gender);
  const step2Done = Boolean(form.state && (form.district || form.mandal));
  const step3Done = Boolean(form.consent_given);

  return (
    <div className={styles.container}>
      <section className={styles.headerCard} aria-labelledby="onboarding-title">
        <h1 id="onboarding-title" className={styles.title}>
          {t('onboarding.title')}
        </h1>
        <p className={styles.subtitle}>{t('onboarding.subtitle')}</p>

        <Notice variant="warm" icon="shield" role="note">
          {t('onboarding.privacyNote')}
        </Notice>

        {safeReturnTo && (
          <Notice variant="warm" icon="info" role="status">
            {t('onboarding.redirectNotice')}
          </Notice>
        )}

        <ol
          aria-label={t('onboarding.progress.label')}
          className={styles.progressList}
        >
          <li
            className={
              step1Done
                ? `${styles.progressStep} ${styles.progressDone}`
                : styles.progressStep
            }
          >
            {step1Done && <Icon name="check" size={16} />}
            <span>{t('onboarding.progress.step1')}</span>
          </li>
          <li
            className={
              step2Done
                ? `${styles.progressStep} ${styles.progressDone}`
                : styles.progressStep
            }
          >
            {step2Done && <Icon name="check" size={16} />}
            <span>{t('onboarding.progress.step2')}</span>
          </li>
          <li
            className={
              step3Done
                ? `${styles.progressStep} ${styles.progressDone}`
                : styles.progressStep
            }
          >
            {step3Done && <Icon name="check" size={16} />}
            <span>{t('onboarding.progress.step3')}</span>
          </li>
        </ol>
      </section>

      {loading ? (
        <section className={styles.groupCard}>
          <p style={{ margin: 0 }}>{t('onboarding.loading')}</p>
        </section>
      ) : (
        <form className={styles.form} onSubmit={handleSave}>
          <section className={styles.groupCard}>
            <h2 className={styles.groupTitle}>
              <Icon name="farmer" size={22} />
              <span>{t('onboarding.groups.personal')}</span>
            </h2>

            <div className={styles.grid}>
              <FormField
                id="profile-name"
                label={t('onboarding.fields.name', 'Full Name')}
                type="text"
                placeholder={t('onboarding.fields.namePlaceholder', 'Enter your name')}
                value={form.name}
                onChange={(e) => updateField('name', e.target.value)}
              />

              <FormField
                id="profile-occupation"
                label={t('onboarding.fields.occupation')}
                type="text"
                placeholder={t('onboarding.fields.occupationPlaceholder')}
                value={form.occupation}
                onChange={(e) => updateField('occupation', e.target.value)}
              />

              <FormField
                id="profile-age"
                label={t('onboarding.fields.age')}
                type="number"
                min="0"
                max="120"
                value={form.age}
                onChange={(e) => updateField('age', e.target.value)}
              />

              <FormField
                id="profile-mobile"
                label={t('onboarding.fields.mobileNumber', 'Mobile Number')}
                type="tel"
                inputMode="numeric"
                autoComplete="tel"
                placeholder={t('onboarding.fields.mobilePlaceholder', '10-digit mobile number (e.g. 9876543210)')}
                value={form.mobile_number}
                onChange={(e) => updateField('mobile_number', e.target.value)}
              />

              <FormField
                id="profile-gender"
                as="select"
                label={t('onboarding.fields.gender')}
                value={form.gender}
                onChange={(e) => updateField('gender', e.target.value)}
              >
                <option value="">{t('onboarding.options.select')}</option>
                <option value="female">{t('onboarding.options.gender.female')}</option>
                <option value="male">{t('onboarding.options.gender.male')}</option>
                <option value="other">{t('onboarding.options.gender.other')}</option>
              </FormField>

              <FormField
                id="profile-social-category"
                as="select"
                label={t('onboarding.fields.socialCategory')}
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
              </FormField>

              <FormField
                id="profile-income-band"
                as="select"
                label={t('onboarding.fields.incomeBand')}
                value={form.income_band}
                onChange={(e) => updateField('income_band', e.target.value)}
              >
                <option value="">{t('onboarding.options.select')}</option>
                <option value="below_1l">{t('onboarding.options.incomeBand.below_1l')}</option>
                <option value="1l_to_2_5l">{t('onboarding.options.incomeBand.1l_to_2_5l')}</option>
                <option value="2_5l_to_8l">{t('onboarding.options.incomeBand.2_5l_to_8l')}</option>
                <option value="above_8l">{t('onboarding.options.incomeBand.above_8l')}</option>
              </FormField>
            </div>

            <label className={styles.checkboxLabel}>
              <input
                type="checkbox"
                checked={form.crop_damaged}
                onChange={(e) => updateField('crop_damaged', e.target.checked)}
              />
              <span>{t('onboarding.fields.cropDamaged')}</span>
            </label>
          </section>

          <section className={styles.groupCard}>
            <h2 className={styles.groupTitle}>
              <Icon name="book" size={22} />
              <span>{t('onboarding.groups.location')}</span>
            </h2>

            <div className={styles.grid}>
              <FormField
                id="profile-state"
                label={t('onboarding.fields.state')}
                type="text"
                value={form.state}
                onChange={(e) => updateField('state', e.target.value)}
              />

              <FormField
                id="profile-district"
                label={t('onboarding.fields.district')}
                type="text"
                placeholder={t('onboarding.fields.districtPlaceholder')}
                value={form.district}
                onChange={(e) => updateField('district', e.target.value)}
              />

              <FormField
                id="profile-mandal"
                label={t('onboarding.fields.mandal')}
                type="text"
                placeholder={t('onboarding.fields.mandalPlaceholder')}
                value={form.mandal}
                onChange={(e) => updateField('mandal', e.target.value)}
              />
            </div>
          </section>

          <section className={styles.groupCard}>
            <h2 className={styles.groupTitle}>
              <Icon name="shield" size={22} />
              <span>{t('onboarding.groups.consent')}</span>
            </h2>

            <label className={styles.checkboxLabel}>
              <input
                type="checkbox"
                checked={form.consent_given}
                onChange={(e) => updateField('consent_given', e.target.checked)}
              />
              <span>{t('onboarding.consentLabel')}</span>
            </label>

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

            <div className={styles.actions}>
              <Button type="submit" variant="primary" disabled={saving}>
                {saving ? t('onboarding.savingButton') : t('onboarding.saveButton')}
              </Button>
              <Button
                type="button"
                variant="warmDanger"
                onClick={handleDelete}
                disabled={deleting}
              >
                {deleting
                  ? t('onboarding.deletingButton')
                  : t('onboarding.deleteButton')}
              </Button>
            </div>
          </section>
        </form>
      )}
    </div>
  );
}

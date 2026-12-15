import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import axe from 'axe-core';
import { MemoryRouter } from 'react-router';
import { AppRoutes } from '../App';
import { AppProvider } from '../context/AppContext';
import i18n from '../i18n';
import * as apiClient from '../api/client';

function renderWithRouter(initialEntries = ['/']) {
  return render(
    <AppProvider>
      <MemoryRouter initialEntries={initialEntries}>
        <AppRoutes />
      </MemoryRouter>
    </AppProvider>
  );
}

describe('SevaMitra AI shell and Phase 1 chat', () => {
  beforeEach(async () => {
    window.sessionStorage.clear();
    await i18n.changeLanguage('en');
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('renders Home page and displays connected backend health status', async () => {
    vi.spyOn(apiClient, 'fetchHealth').mockResolvedValue({
      status: 'ok',
      service: 'SevaMitra AI',
      version: '0.1.0',
      environment: 'development',
      llm_provider: 'mock',
    });

    renderWithRouter(['/']);

    expect(
      screen.getByRole('heading', { name: /find government schemes in plain language/i })
    ).toBeInTheDocument();
    expect(
      await screen.findByText(/connected to backend api \(mock mode, v0\.1\.0\)/i)
    ).toBeInTheDocument();
  });

  it('switches language to Telugu and Hindi via the header selector', async () => {
    vi.spyOn(apiClient, 'fetchHealth').mockRejectedValue(new Error('offline'));
    const user = userEvent.setup();

    renderWithRouter(['/']);

    expect(
      await screen.findByText(/unable to reach backend api/i)
    ).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /తెలుగు/i }));
    expect(
      await screen.findByRole('heading', {
        name: /సాధారణ భాషలో ప్రభుత్వ పథకాలను కనుగొనండి/i,
      })
    ).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /हिन्दी/i }));
    expect(
      await screen.findByRole('heading', {
        name: /सरल भाषा में सरकारी योजनाएँ खोजें/i,
      })
    ).toBeInTheDocument();
  });

  it('submits a farmer query and renders ranked SAMPLE scheme with source', async () => {
    vi.spyOn(apiClient, 'fetchHealth').mockResolvedValue({
      status: 'ok',
      llm_provider: 'mock',
      version: '0.1.0',
    });
    const chatSpy = vi.spyOn(apiClient, 'postChat').mockResolvedValue({
      session_id: 'citizen-1',
      language: 'en',
      category: 'agriculture',
      need: 'I am a farmer and my crop failed',
      advisory_only: true,
      reply: 'Advisory summary: Top match is SAMPLE Farmer Crop Loss Relief Scheme.',
      schemes: [
        {
          id: 'sample-farmer-crop-loss-relief',
          name: 'SAMPLE Farmer Crop Loss Relief Scheme',
          is_sample: true,
          level: 'state',
          category: 'agriculture',
          benefit: 'Sample advisory benefit for crop loss.',
          score: 0.91,
          reason: 'Matches agriculture category; Relevant keywords: crop, farmer',
          source_url: 'https://example.gov.in/sample-farmer-crop-loss-relief',
          last_verified: '2026-12-01',
        },
      ],
    });
    const user = userEvent.setup();

    renderWithRouter(['/']);
    expect(
      await screen.findByText(/connected to backend api/i)
    ).toBeInTheDocument();

    const input = screen.getByLabelText(/describe your need/i);
    await user.type(input, 'I am a farmer and my crop failed');
    await user.click(screen.getByRole('button', { name: /find schemes/i }));

    expect(chatSpy).toHaveBeenCalledWith(
      expect.objectContaining({
        message: 'I am a farmer and my crop failed',
        language: 'en',
      })
    );
    expect(
      await screen.findByRole('heading', {
        name: /SAMPLE Farmer Crop Loss Relief Scheme/i,
      })
    ).toBeInTheDocument();
    expect(screen.getByText(/sample data/i)).toBeInTheDocument();
    expect(
      screen.getByRole('link', {
        name: /https:\/\/example\.gov\.in\/sample-farmer-crop-loss-relief/i,
      })
    ).toBeInTheDocument();
    expect(screen.getByText(/2026-12-01/)).toBeInTheDocument();
  });

  it('shows empty and error states cleanly for chat queries', async () => {
    vi.spyOn(apiClient, 'fetchHealth').mockResolvedValue({
      status: 'ok',
      llm_provider: 'mock',
      version: '0.1.0',
    });
    vi.spyOn(apiClient, 'postChat')
      .mockResolvedValueOnce({
        session_id: 'citizen-1',
        language: 'en',
        category: 'general',
        need: 'unknown',
        advisory_only: true,
        reply: 'No matching schemes were found.',
        schemes: [],
      })
      .mockRejectedValueOnce(new Error('network error'));
    const user = userEvent.setup();

    renderWithRouter(['/']);
    expect(
      await screen.findByText(/connected to backend api/i)
    ).toBeInTheDocument();

    const input = screen.getByLabelText(/describe your need/i);
    await user.type(input, 'obscure request');
    await user.click(screen.getByRole('button', { name: /find schemes/i }));
    expect(
      await screen.findByText(/no matching schemes were found in our knowledge base/i)
    ).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /find schemes/i }));
    expect(
      await screen.findByRole('alert')
    ).toHaveTextContent(/could not fetch scheme recommendations/i);
  });

  it('navigates across placeholder pages', async () => {
    vi.spyOn(apiClient, 'fetchHealth').mockResolvedValue({
      status: 'ok',
      llm_provider: 'mock',
      version: '0.1.0',
    });
    const user = userEvent.setup();

    renderWithRouter(['/']);
    expect(
      await screen.findByText(/connected to backend api/i)
    ).toBeInTheDocument();

    await user.click(screen.getByRole('link', { name: /action plan/i }));
    expect(
      screen.getByRole('heading', { name: /personalised action plan/i })
    ).toBeInTheDocument();
  });

  it('requires consent on Onboarding and saves/deletes non-sensitive profile', async () => {
    vi.spyOn(apiClient, 'fetchProfile').mockRejectedValue(new Error('not found'));
    const saveSpy = vi.spyOn(apiClient, 'saveProfile').mockResolvedValue({
      session_id: 'citizen-1',
      occupation: 'farmer',
      age: 35,
      state: 'Telangana',
      consent_given: true,
    });
    const deleteSpy = vi.spyOn(apiClient, 'deleteProfile').mockResolvedValue({
      session_id: 'citizen-1',
      deleted: true,
    });
    const user = userEvent.setup();

    renderWithRouter(['/onboarding']);

    const saveBtn = await screen.findByRole('button', { name: /save profile/i });
    await user.click(saveBtn);
    expect(
      await screen.findByRole('alert')
    ).toHaveTextContent(/tick the consent box/i);

    await user.type(screen.getByLabelText(/occupation/i), 'farmer');
    await user.type(screen.getByLabelText(/age \(years\)/i), '35');
    await user.click(screen.getByLabelText(/i consent to saving/i));
    await user.click(saveBtn);

    expect(saveSpy).toHaveBeenCalled();
    expect(
      await screen.findByRole('status')
    ).toHaveTextContent(/profile saved with your consent/i);

    await user.click(screen.getByRole('button', { name: /delete saved profile/i }));
    expect(deleteSpy).toHaveBeenCalled();
    expect(
      await screen.findByRole('status')
    ).toHaveTextContent(/saved profile deleted/i);
  });

  it('renders SchemeDetail deterministic checklist with icons/text and recheck', async () => {
    vi.spyOn(apiClient, 'fetchSchemeById').mockResolvedValue({
      id: 'sample-farmer-crop-loss-relief',
      name: 'SAMPLE Farmer Crop Loss Relief Scheme',
      is_sample: true,
      level: 'state',
      category: 'agriculture',
      benefit: 'Sample relief per acre.',
      eligibility: [],
      documents: ['Identity proof', 'Land ownership or cultivation record'],
      steps: ['Visit Mandal Agriculture Office'],
      source_url: 'https://example.gov.in/sample-farmer-crop-loss-relief',
      last_verified: '2026-12-01',
    });
    const eligSpy = vi
      .spyOn(apiClient, 'checkSchemeEligibility')
      .mockResolvedValueOnce({
        scheme_id: 'sample-farmer-crop-loss-relief',
        overall_status: 'More information needed',
        missing_fields: ['age'],
        criteria: [
          {
            field: 'occupation',
            op: 'equals',
            expected: 'farmer',
            actual: 'farmer',
            label: 'Applicant works as a farmer',
            status: 'met',
          },
          {
            field: 'age',
            op: 'gte',
            expected: 18,
            actual: null,
            label: 'Applicant is 18 years or older',
            status: 'unknown',
          },
        ],
      })
      .mockResolvedValueOnce({
        scheme_id: 'sample-farmer-crop-loss-relief',
        overall_status: 'Likely eligible',
        missing_fields: [],
        criteria: [
          {
            field: 'occupation',
            op: 'equals',
            expected: 'farmer',
            actual: 'farmer',
            label: 'Applicant works as a farmer',
            status: 'met',
          },
          {
            field: 'age',
            op: 'gte',
            expected: 18,
            actual: 30,
            label: 'Applicant is 18 years or older',
            status: 'met',
          },
        ],
      });
    const user = userEvent.setup();

    renderWithRouter(['/schemes/sample-farmer-crop-loss-relief']);

    expect(
      await screen.findByRole('heading', {
        name: /SAMPLE Farmer Crop Loss Relief Scheme/i,
      })
    ).toBeInTheDocument();
    expect(screen.getByText(/^Met$/)).toBeInTheDocument();
    expect(screen.getByText(/^Unknown$/)).toBeInTheDocument();

    await user.type(screen.getByLabelText(/age \(years\)/i), '30');
    await user.click(screen.getByRole('button', { name: /re-check eligibility/i }));

    expect(eligSpy).toHaveBeenCalledTimes(2);
    expect(
      await screen.findByText(/Likely eligible/i)
    ).toBeInTheDocument();
  });

  it('renders Results filter and Checklist page items', async () => {
    vi.spyOn(apiClient, 'fetchSchemes').mockResolvedValue([
      {
        id: 'sample-farmer-crop-loss-relief',
        name: 'SAMPLE Farmer Crop Loss Relief Scheme',
        is_sample: true,
        level: 'state',
        category: 'agriculture',
        benefit: 'Sample relief',
        source_url: 'https://example.gov.in/sample-farmer-crop-loss-relief',
        last_verified: '2026-12-01',
      },
    ]);
    vi.spyOn(apiClient, 'fetchMultiChecklist').mockResolvedValue({
      items: [
        {
          document: 'Identity proof',
          required_by: ['SAMPLE Farmer Crop Loss Relief Scheme'],
          scheme_ids: ['sample-farmer-crop-loss-relief'],
          note: null,
        },
      ],
      total_documents: 1,
      scheme_count: 1,
    });

    const user = userEvent.setup();
    renderWithRouter(['/results']);
    expect(
      await screen.findByRole('heading', {
        name: /SAMPLE Farmer Crop Loss Relief Scheme/i,
      })
    ).toBeInTheDocument();

    await user.click(screen.getByRole('link', { name: /checklist/i }));
    expect(
      await screen.findByLabelText(/mark identity proof as ready/i)
    ).toBeInTheDocument();
    expect(
      screen.getByRole('button', { name: /download checklist/i })
    ).toBeInTheDocument();
  });

  it('generates an Action Plan with local permissions and PDF download link', async () => {
    vi.spyOn(apiClient, 'fetchSchemes').mockResolvedValue([
      {
        id: 'sample-farmer-crop-loss-relief',
        name: 'SAMPLE Farmer Crop Loss Relief Scheme',
      },
    ]);
    const planSpy = vi.spyOn(apiClient, 'createActionPlan').mockResolvedValue({
      id: 'plan-abc123',
      session_id: 'citizen-1',
      language: 'te',
      advisory_only: true,
      schemes: [
        {
          id: 'sample-farmer-crop-loss-relief',
          name: 'SAMPLE Farmer Crop Loss Relief Scheme',
          is_sample: true,
          level: 'state',
          category: 'agriculture',
          benefit: 'Sample relief',
          source_url: 'https://example.gov.in/sample-farmer-crop-loss-relief',
          last_verified: '2026-12-01',
          eligibility: { overall_status: 'Likely eligible', criteria: [] },
        },
      ],
      documents: [
        {
          document: 'Identity proof',
          required_by: ['SAMPLE Farmer Crop Loss Relief Scheme'],
          scheme_ids: ['sample-farmer-crop-loss-relief'],
        },
      ],
      permissions: [
        {
          id: 'sample-crop-damage-panchanama',
          name: 'SAMPLE Mandal Crop Damage Inspection Note',
          is_sample: true,
          level: 'local',
          category: 'agriculture',
          issuing_authority: 'Mandal Agriculture Officer',
          status: 'Likely required',
          source_url: 'https://example.gov.in/sample-crop-damage-panchanama',
          last_verified: '2026-12-01',
        },
      ],
      steps: ['SAMPLE Farmer Crop Loss Relief Scheme: Visit Mandal office'],
    });
    const user = userEvent.setup();

    renderWithRouter(['/action-plan']);
    const genBtn = await screen.findByRole('button', {
      name: /generate action plan/i,
    });
    await user.click(screen.getByRole('button', { name: /తెలుగు/i }));
    await user.click(genBtn);

    expect(planSpy).toHaveBeenCalledWith(
      expect.objectContaining({ language: 'te' })
    );
    expect(
      await screen.findByText(/SAMPLE Mandal Crop Damage Inspection Note/i)
    ).toBeInTheDocument();
    expect(
      screen.getByRole('link', { name: /PDF డౌన్‌లోడ్ చేయండి/i })
    ).toHaveAttribute('href', expect.stringContaining('/api/plans/plan-abc123/pdf'));
  });

  it('submits citizen feedback and loads Admin Console after login', async () => {
    const fbSpy = vi.spyOn(apiClient, 'submitFeedback').mockResolvedValue({
      id: 7,
      status: 'open',
    });
    const loginSpy = vi.spyOn(apiClient, 'adminLogin').mockResolvedValue({
      access_token: 'jwt-token-1',
      token_type: 'bearer',
      expires_in_minutes: 60,
    });
    vi.spyOn(apiClient, 'adminListSchemes').mockResolvedValue([
      {
        id: 'sample-farmer-crop-loss-relief',
        name: 'SAMPLE Farmer Crop Loss Relief Scheme',
        category: 'agriculture',
        last_verified: '2026-12-01',
      },
    ]);
    vi.spyOn(apiClient, 'adminListPermissions').mockResolvedValue([]);
    vi.spyOn(apiClient, 'adminListFeedback').mockResolvedValue([]);
    const user = userEvent.setup();

    renderWithRouter(['/feedback']);
    await user.type(
      screen.getByLabelText(/your message/i),
      'Helpful farmer guidance.'
    );
    await user.click(screen.getByRole('button', { name: /submit feedback/i }));
    expect(fbSpy).toHaveBeenCalled();
    expect(await screen.findByRole('status')).toHaveTextContent('#7');

    await user.click(screen.getByRole('link', { name: /admin/i }));
    await user.type(screen.getByLabelText(/username/i), 'admin');
    await user.type(screen.getByLabelText(/password/i), 'secret');
    await user.click(screen.getByRole('button', { name: /sign in/i }));

    expect(loginSpy).toHaveBeenCalledWith('admin', 'secret');
    expect(
      await screen.findByText(/SAMPLE Farmer Crop Loss Relief Scheme/i)
    ).toBeInTheDocument();
  });

  it('passes axe-core accessibility checks on key pages', async () => {
    vi.spyOn(apiClient, 'fetchHealth').mockResolvedValue({
      status: 'ok',
      llm_provider: 'mock',
      version: '0.1.0',
    });
    vi.spyOn(apiClient, 'fetchSchemes').mockResolvedValue([
      {
        id: 'sample-farmer-crop-loss-relief',
        name: 'SAMPLE Farmer Crop Loss Relief Scheme',
        is_sample: true,
        level: 'state',
        category: 'agriculture',
        benefit: 'Sample relief',
        source_url: 'https://example.gov.in/sample-farmer-crop-loss-relief',
        last_verified: '2026-12-01',
      },
    ]);
    vi.spyOn(apiClient, 'fetchProfile').mockRejectedValue(new Error('not found'));

    for (const route of ['/', '/onboarding', '/results', '/feedback', '/admin']) {
      const { container, unmount } = renderWithRouter([route]);
      await screen.findByRole('main');
      const results = await axe.run(container, {
        rules: {
          // jsdom has no computed canvas/CSS layout for color-contrast; contrast
          // is verified in design tokens and checked separately.
          'color-contrast': { enabled: false },
        },
      });
      expect(results.violations).toEqual([]);
      unmount();
    }
  });
});

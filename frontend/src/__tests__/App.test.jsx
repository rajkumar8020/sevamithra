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

  it('renders Home page with SevaMitra hero, tagline, categories, and no search UI', async () => {
    renderWithRouter(['/']);

    expect(
      screen.getByRole('heading', { name: /^SevaMitra$/i })
    ).toBeInTheDocument();
    expect(
      screen.getByText(/empowering citizens, simplifying access, transforming lives/i)
    ).toBeInTheDocument();
    expect(screen.queryByLabelText(/describe your need/i)).not.toBeInTheDocument();
    expect(
      screen.queryByRole('button', { name: /find schemes/i })
    ).not.toBeInTheDocument();
    expect(
      screen.getByRole('button', { name: /farmers/i })
    ).toBeInTheDocument();
    expect(
      screen.queryByText(/connected to backend api/i)
    ).not.toBeInTheDocument();
  });

  it('switches language to Telugu and Hindi via the header selector', async () => {
    const user = userEvent.setup();

    renderWithRouter(['/']);

    await user.click(screen.getByRole('button', { name: /తెలుగు/i }));
    expect(
      await screen.findByText(/పౌరులకు సాధికారత, సులభమైన ప్రాప్యత, జీవితాలలో మార్పు/i)
    ).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /हिन्दी/i }));
    expect(
      await screen.findByText(/नागरिकों का सशक्तिकरण, सरल पहुँच, जीवन में बदलाव/i)
    ).toBeInTheDocument();
  });

  it('submits a farmer query on Search page and renders ranked scheme with source', async () => {
    vi.spyOn(apiClient, 'fetchHealth').mockResolvedValue({
      status: 'ok',
      llm_provider: 'mock',
      version: '0.1.0',
    });
    vi.spyOn(apiClient, 'fetchSchemes').mockResolvedValue([]);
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

    renderWithRouter(['/search']);

    const input = await screen.findByLabelText(/describe your need/i);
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

  it('opens full scheme details when clicking a searched scheme and preserves state on Back', async () => {
    vi.spyOn(apiClient, 'fetchHealth').mockResolvedValue({
      status: 'ok',
      llm_provider: 'mock',
      version: '0.1.0',
    });
    vi.spyOn(apiClient, 'fetchSchemes').mockResolvedValue([]);
    const chatSpy = vi.spyOn(apiClient, 'postChat').mockResolvedValue({
      session_id: 'citizen-1',
      language: 'en',
      category: 'agriculture',
      need: 'PM-KISAN',
      advisory_only: true,
      reply: 'Advisory only: Matching schemes found include PM-KISAN Samman Nidhi.',
      schemes: [
        {
          id: 'pm-kisan-samman-nidhi',
          name: 'PM-KISAN Samman Nidhi',
          is_sample: false,
          level: 'central',
          category: 'agriculture',
          benefit: 'PM-KISAN Samman Nidhi (Agriculture & Farmer Support).',
          score: 0.85,
          reason: 'Direct match to your search',
          source_url: 'https://pmkisan.gov.in/',
          last_verified: '2026-12-16',
        },
      ],
    });
    vi.spyOn(apiClient, 'fetchSchemeById').mockResolvedValue({
      id: 'pm-kisan-samman-nidhi',
      name: 'PM-KISAN Samman Nidhi',
      is_sample: false,
      level: 'central',
      category: 'agriculture',
      department: 'Ministry of Agriculture and Farmers Welfare',
      objective: 'Support small and marginal farmer families.',
      benefit: 'PM-KISAN Samman Nidhi (Agriculture & Farmer Support).',
      eligibility: [],
      documents: ['Identity proof', 'Address proof', 'Bank passbook'],
      steps: ['Visit https://pmkisan.gov.in/'],
      deadlines: null,
      helpline: null,
      source_url: 'https://pmkisan.gov.in/',
      last_verified: '2026-12-16',
    });
    vi.spyOn(apiClient, 'checkSchemeEligibility').mockResolvedValue({
      scheme_id: 'pm-kisan-samman-nidhi',
      overall_status: 'More information needed',
      missing_fields: ['occupation'],
      criteria: [
        {
          field: 'occupation',
          op: 'equals',
          expected: 'farmer',
          actual: null,
          label: 'You are a farmer',
          status: 'unknown',
        },
      ],
    });
    const user = userEvent.setup();

    renderWithRouter(['/search']);
    await user.type(screen.getByLabelText(/describe your need/i), 'PM-KISAN');
    await user.click(screen.getByRole('button', { name: /find schemes/i }));

    expect(chatSpy).toHaveBeenCalledTimes(1);
    const schemeLink = await screen.findByRole('link', {
      name: /PM-KISAN Samman Nidhi/i,
    });
    await user.click(schemeLink);

    expect(
      await screen.findByText(/Ministry of Agriculture and Farmers Welfare/i)
    ).toBeInTheDocument();
    expect(
      screen.getByText(/Support small and marginal farmer families\./i)
    ).toBeInTheDocument();
    expect(screen.queryByText(/Deadlines:/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Helpline:/i)).not.toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /^back$/i }));
    expect(
      await screen.findByRole('heading', { name: /search schemes/i })
    ).toBeInTheDocument();
    expect(
      screen.getByRole('link', { name: /PM-KISAN Samman Nidhi/i })
    ).toBeInTheDocument();
  });

  it('shows empty and error states cleanly for chat queries on Search page', async () => {
    vi.spyOn(apiClient, 'fetchHealth').mockResolvedValue({
      status: 'ok',
      llm_provider: 'mock',
      version: '0.1.0',
    });
    vi.spyOn(apiClient, 'fetchSchemes').mockResolvedValue([]);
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

    renderWithRouter(['/search']);

    const input = await screen.findByLabelText(/describe your need/i);
    await user.type(input, 'obscure request');
    await user.click(screen.getByRole('button', { name: /find schemes/i }));
    expect(
      await screen.findByText(/no matching schemes found\. try rephrasing or browse by category\./i)
    ).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /find schemes/i }));
    expect(
      await screen.findByRole('alert')
    ).toHaveTextContent(/could not fetch scheme recommendations/i);
  });

  it('navigates across placeholder pages', async () => {
    const user = userEvent.setup();

    renderWithRouter(['/']);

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
    await user.type(screen.getByLabelText(/mobile number/i), '9876543210');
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

  it('navigates from Home category tile to Search category list and Checklist page', async () => {
    const fetchSpy = vi
      .spyOn(apiClient, 'fetchSchemes')
      .mockResolvedValueOnce([
        {
          id: 'pm-kisan-samman-nidhi',
          name: 'PM-KISAN Samman Nidhi',
          is_sample: false,
          level: 'central',
          category: 'agriculture',
          benefit: 'Income support',
          source_url: 'https://pmkisan.gov.in/',
          last_verified: '2026-12-16',
        },
      ])
      .mockResolvedValueOnce([])
      .mockResolvedValue([
        {
          id: 'pm-kisan-samman-nidhi',
          name: 'PM-KISAN Samman Nidhi',
        },
      ]);
    vi.spyOn(apiClient, 'fetchMultiChecklist').mockResolvedValue({
      items: [
        {
          document: 'Identity proof',
          required_by: ['PM-KISAN Samman Nidhi'],
          scheme_ids: ['pm-kisan-samman-nidhi'],
          note: null,
        },
      ],
      total_documents: 1,
      scheme_count: 1,
    });

    const user = userEvent.setup();
    renderWithRouter(['/']);
    await user.click(screen.getByRole('button', { name: /farmers/i }));

    expect(fetchSpy).toHaveBeenCalledWith('agriculture');
    expect(
      await screen.findByRole('heading', { name: /PM-KISAN Samman Nidhi/i })
    ).toBeInTheDocument();

    await user.selectOptions(screen.getByLabelText(/filter by category/i), 'health');
    expect(
      await screen.findByText(/no schemes available in this category yet\./i)
    ).toBeInTheDocument();

    await user.click(screen.getByRole('link', { name: /checklist/i }));
    expect(
      await screen.findByLabelText(/mark identity proof as ready/i)
    ).toBeInTheDocument();
    const downloadSpy = vi
      .spyOn(apiClient, 'downloadMultiChecklistPdf')
      .mockResolvedValue(new Blob(['%PDF-1.4'], { type: 'application/pdf' }));
    const originalCreateObjectURL = URL.createObjectURL;
    const originalRevokeObjectURL = URL.revokeObjectURL;
    URL.createObjectURL = vi.fn(() => 'blob:mock-checklist');
    URL.revokeObjectURL = vi.fn();

    const downloadBtn = screen.getByRole('button', { name: /download checklist \(\.pdf\)/i });
    expect(downloadBtn).toBeInTheDocument();
    await user.click(downloadBtn);
    expect(downloadSpy).toHaveBeenCalledTimes(1);

    const viewBtn = screen.getByRole('link', { name: /view checklist/i });
    expect(viewBtn).toHaveAttribute(
      'href',
      expect.stringContaining('inline=true')
    );
    expect(
      screen.queryByLabelText(/mobile/i)
    ).not.toBeInTheDocument();

    URL.createObjectURL = originalCreateObjectURL;
    URL.revokeObjectURL = originalRevokeObjectURL;
  });

  it('generates an Action Plan with local permissions and PDF download link', async () => {
    vi.spyOn(apiClient, 'fetchProfile').mockResolvedValue({
      session_id: 'citizen-1',
      occupation: 'farmer',
      age: 35,
      mobile_number: '9876543210',
      state: 'Telangana',
      consent_given: true,
    });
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

  it('redirects to profile onboarding when incomplete and returns to auto-generate Action Plan', async () => {
    vi.spyOn(apiClient, 'fetchSchemes').mockResolvedValue([
      {
        id: 'pradhan-mantri-fasal-bima-yojana',
        name: 'Pradhan Mantri Fasal Bima Yojana',
      },
    ]);
    const notFoundErr = Object.assign(new Error('Not found'), {
      response: { status: 404 },
    });
    const fetchProfileSpy = vi
      .spyOn(apiClient, 'fetchProfile')
      .mockRejectedValueOnce(notFoundErr)
      .mockRejectedValueOnce(notFoundErr)
      .mockResolvedValue({
        session_id: 'citizen-1',
        occupation: 'farmer',
        age: 35,
        mobile_number: '9876543210',
        state: 'Telangana',
        consent_given: true,
      });
    const saveSpy = vi.spyOn(apiClient, 'saveProfile').mockResolvedValue({
      session_id: 'citizen-1',
      occupation: 'farmer',
      age: 35,
      mobile_number: '9876543210',
      state: 'Telangana',
      consent_given: true,
    });
    const planSpy = vi.spyOn(apiClient, 'createActionPlan').mockResolvedValue({
      id: 'plan-auto1',
      session_id: 'citizen-1',
      language: 'en',
      advisory_only: true,
      schemes: [
        {
          id: 'pradhan-mantri-fasal-bima-yojana',
          name: 'Pradhan Mantri Fasal Bima Yojana',
          is_sample: false,
          level: 'central',
          category: 'agriculture',
          benefit: 'Crop insurance support.',
          source_url: 'https://pmfby.gov.in/',
          last_verified: '2026-12-16',
          eligibility: { overall_status: 'Likely eligible', criteria: [] },
        },
      ],
      documents: [
        {
          document: 'Identity proof',
          required_by: ['Pradhan Mantri Fasal Bima Yojana'],
          scheme_ids: ['pradhan-mantri-fasal-bima-yojana'],
        },
      ],
      permissions: [],
      steps: ['Pradhan Mantri Fasal Bima Yojana: Visit https://pmfby.gov.in/'],
    });
    const user = userEvent.setup();

    renderWithRouter(['/action-plan']);
    const genBtn = await screen.findByRole('button', {
      name: /generate action plan/i,
    });
    await user.click(genBtn);

    expect(
      await screen.findByRole('heading', { name: /citizen profile & location/i })
    ).toBeInTheDocument();

    await user.type(screen.getByLabelText(/occupation/i), 'farmer');
    await user.type(screen.getByLabelText(/age \(years\)/i), '35');
    await user.type(screen.getByLabelText(/mobile number/i), '9876543210');
    await user.click(screen.getByLabelText(/i consent to saving/i));
    await user.click(screen.getByRole('button', { name: /save profile/i }));

    expect(saveSpy).toHaveBeenCalledWith(
      expect.any(String),
      expect.objectContaining({ mobile_number: '9876543210' })
    );
    expect(fetchProfileSpy).toHaveBeenCalled();
    expect(
      await screen.findByRole('link', { name: /download multilingual pdf/i })
    ).toHaveAttribute('href', expect.stringContaining('/api/plans/plan-auto1/pdf'));
    expect(
      screen.getByRole('link', { name: /view checklist/i })
    ).toHaveAttribute(
      'href',
      '/checklist?schemes=pradhan-mantri-fasal-bima-yojana'
    );
    expect(planSpy).toHaveBeenCalledWith(
      expect.objectContaining({
        schemeIds: ['pradhan-mantri-fasal-bima-yojana'],
      })
    );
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

    await user.click(screen.getByRole('link', { name: /login/i }));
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

    for (const route of ['/', '/onboarding', '/search', '/feedback', '/admin']) {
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

  it('omits A-/A/A+ text size controls and displays localized scheme names on language switch', async () => {
    vi.spyOn(apiClient, 'fetchSchemes').mockResolvedValue([
      {
        id: 'pm-kisan-samman-nidhi',
        name: 'PM-KISAN Samman Nidhi',
        name_te: 'పీఎం-కిసాన్ సమ్మాన్ నిధి',
        name_hi: 'पीएम-किसान सम्मान निधि',
        is_sample: false,
        level: 'central',
        category: 'agriculture',
        benefit: 'Income support for eligible farmer families.',
        source_url: 'https://pmkisan.gov.in/',
        last_verified: '2026-12-16',
        deadlines: 'Check official portal',
      },
    ]);

    const user = userEvent.setup();
    renderWithRouter(['/search']);

    expect(
      await screen.findByRole('heading', { name: 'PM-KISAN Samman Nidhi' })
    ).toBeInTheDocument();
    expect(screen.getByText('Last date to apply:')).toBeInTheDocument();
    expect(screen.getByText('Check official portal')).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'A-' })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'A+' })).not.toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /తెలుగు/i }));
    expect(
      await screen.findByRole('heading', { name: 'పీఎం-కిసాన్ సమ్మాన్ నిధి' })
    ).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /हिन्दी/i }));
    expect(
      await screen.findByRole('heading', { name: 'पीएम-किसान सम्मान निधि' })
    ).toBeInTheDocument();
  });

  it('opens HelpChatbot on any page and answers trained citizen questions', async () => {
    const assistSpy = vi.spyOn(apiClient, 'askHelpAssistant').mockResolvedValue({
      reply: 'Eligibility shows Unknown when a required profile field is missing.',
      topic: 'eligibility_unknown',
      suggestions: [{ label: 'Complete Profile', to: '/onboarding' }],
      advisory_only: true,
    });

    const user = userEvent.setup();
    renderWithRouter(['/feedback']);

    expect(
      screen.getByRole('button', { name: /how can i help you\?/i })
    ).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: /ask sevamitra help/i }));
    expect(
      await screen.findByRole('dialog', { name: /sevamitra help assistant/i })
    ).toBeInTheDocument();

    await user.click(
      screen.getByRole('button', { name: /why does eligibility show unknown\?/i })
    );

    expect(assistSpy).toHaveBeenCalledWith({
      message: 'Why does eligibility show Unknown?',
      language: 'en',
    });
    expect(
      await screen.findByText(/eligibility shows unknown when a required profile field is missing/i)
    ).toBeInTheDocument();
    expect(
      screen.getByRole('link', { name: /complete profile/i })
    ).toHaveAttribute('href', '/onboarding');
  });
});

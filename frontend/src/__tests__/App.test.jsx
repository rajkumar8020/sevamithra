import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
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

    const selector = screen.getByRole('combobox', { name: /language/i });
    await user.selectOptions(selector, 'te');
    expect(
      await screen.findByRole('heading', {
        name: /సాధారణ భాషలో ప్రభుత్వ పథకాలను కనుగొనండి/i,
      })
    ).toBeInTheDocument();

    await user.selectOptions(selector, 'hi');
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
});

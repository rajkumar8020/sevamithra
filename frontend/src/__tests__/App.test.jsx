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

describe('SevaMitra AI shell', () => {
  beforeEach(async () => {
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

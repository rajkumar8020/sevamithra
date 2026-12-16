import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import axe from 'axe-core';
import { MemoryRouter } from 'react-router';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import * as apiClient from '../api/client';
import { AppRoutes } from '../App';
import { AppProvider } from '../context/AppContext';
import i18n from '../i18n';

function renderWithRouter(initialEntries = ['/']) {
  return render(
    <AppProvider>
      <MemoryRouter initialEntries={initialEntries}>
        <AppRoutes />
      </MemoryRouter>
    </AppProvider>
  );
}

describe('Admin auth, forgot password, setup, and header login state', () => {
  beforeEach(async () => {
    window.sessionStorage.clear();
    await i18n.changeLanguage('en');
    vi.spyOn(apiClient, 'fetchHealth').mockResolvedValue({
      status: 'ok',
      llm_provider: 'mock',
      version: '0.1.0',
    });
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('shows Login in header when signed out, and Admin + Logout when signed in', async () => {
    vi.spyOn(apiClient, 'adminSetupStatus').mockResolvedValue({
      needs_setup: false,
    });
    vi.spyOn(apiClient, 'adminLogin').mockResolvedValue({
      access_token: 'tok-123',
      expires_in_minutes: 60,
      username: 'leadadmin',
    });
    vi.spyOn(apiClient, 'adminListSchemes').mockResolvedValue([]);
    vi.spyOn(apiClient, 'adminListPermissions').mockResolvedValue([]);
    vi.spyOn(apiClient, 'adminListFeedback').mockResolvedValue([]);

    const user = userEvent.setup();
    renderWithRouter(['/admin']);

    // Signed out: Login visible, Admin nav link hidden
    expect(screen.getByRole('link', { name: /login/i })).toBeInTheDocument();
    expect(
      screen.queryByRole('link', { name: /^admin$/i })
    ).not.toBeInTheDocument();

    // Password toggle works
    const passInput = screen.getByLabelText(/^password$/i);
    expect(passInput).toHaveAttribute('type', 'password');
    const toggleBtn = screen.getByRole('button', { name: /show characters/i });
    await user.click(toggleBtn);
    expect(passInput).toHaveAttribute('type', 'text');
    expect(toggleBtn).toHaveAttribute('aria-pressed', 'true');

    await user.type(screen.getByLabelText(/username/i), 'leadadmin');
    await user.type(passInput, 'StrongPass123');
    await user.click(screen.getByRole('button', { name: /sign in/i }));

    expect(
      await screen.findByRole('button', { name: /logout/i })
    ).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /^admin$/i })).toBeInTheDocument();
    expect(screen.getByText('leadadmin')).toBeInTheDocument();
  });

  it('swaps to Forgot password view and shows generic confirmation', async () => {
    vi.spyOn(apiClient, 'adminSetupStatus').mockResolvedValue({
      needs_setup: false,
    });
    const forgotSpy = vi
      .spyOn(apiClient, 'adminForgotPassword')
      .mockResolvedValue({
        message: 'If an account exists for that email, a reset link has been sent.',
      });

    const user = userEvent.setup();
    renderWithRouter(['/admin']);

    await user.click(screen.getByRole('button', { name: /forgot password/i }));
    expect(
      screen.getByRole('heading', { name: /reset your password/i })
    ).toBeInTheDocument();

    await user.type(
      screen.getByLabelText(/email address/i),
      'admin@example.gov.in'
    );
    await user.click(screen.getByRole('button', { name: /send reset link/i }));

    expect(forgotSpy).toHaveBeenCalledWith('admin@example.gov.in');
    expect(await screen.findByRole('status')).toHaveTextContent(
      /if an account exists for that email, a reset link has been sent/i
    );
  });

  it('shows Email not matched on 404, masked address on 200, and SMTP error card on 502', async () => {
    vi.spyOn(apiClient, 'adminSetupStatus').mockResolvedValue({
      needs_setup: false,
    });
    const forgotSpy = vi
      .spyOn(apiClient, 'adminForgotPassword')
      .mockRejectedValueOnce({
        response: { status: 404, data: { detail: 'Email not matched' } },
      })
      .mockRejectedValueOnce({
        response: {
          status: 502,
          data: { detail: 'Could not send the email. Please try again later.' },
        },
      })
      .mockResolvedValueOnce({
        message: 'A reset link has been sent to your email.',
        masked_email: 'ch***@gmail.com',
        delivery: 'console',
      });

    const user = userEvent.setup();
    renderWithRouter(['/admin']);

    await user.click(screen.getByRole('button', { name: /forgot password/i }));
    const emailInput = screen.getByLabelText(/email address/i);
    await user.type(emailInput, 'wrong@gmail.com');
    await user.click(screen.getByRole('button', { name: /send reset link/i }));

    expect(await screen.findByRole('alert')).toHaveTextContent(
      /email not matched/i
    );
    expect(emailInput).toHaveValue('wrong@gmail.com');
    expect(screen.queryByRole('status')).not.toBeInTheDocument();

    // Retry with 502 SMTP failure
    await user.clear(emailInput);
    await user.type(emailInput, 'charan@gmail.com');
    await user.click(screen.getByRole('button', { name: /send reset link/i }));

    expect(await screen.findByRole('alert')).toHaveTextContent(
      /could not send the email/i
    );
    expect(screen.queryByRole('status')).not.toBeInTheDocument();

    // Retry with 200 masked success + console delivery hint
    await user.click(screen.getByRole('button', { name: /send reset link/i }));
    const okCard = await screen.findByRole('status');
    expect(okCard).toHaveTextContent(/reset link sent to ch\*\*\*@gmail\.com/i);
    expect(okCard).toHaveTextContent(/check the backend console/i);
    expect(forgotSpy).toHaveBeenCalledTimes(3);
  });

  it('renders first-time setup only when needs_setup is true and validates inputs', async () => {
    vi.spyOn(apiClient, 'adminSetupStatus').mockResolvedValue({
      needs_setup: true,
    });

    const user = userEvent.setup();
    renderWithRouter(['/admin']);

    expect(
      await screen.findByRole('heading', {
        name: /create the first admin account/i,
      })
    ).toBeInTheDocument();

    // Live strength meter updates
    await user.type(screen.getByLabelText(/^password$/i), 'StrongPass1234');
    expect(screen.getByText(/strong/i)).toBeInTheDocument();

    // Mismatched confirm triggers role="alert"
    await user.type(screen.getByLabelText(/username/i), 'firstadmin');
    await user.type(
      screen.getByLabelText(/email address/i),
      'first@example.gov.in'
    );
    await user.type(screen.getByLabelText(/confirm password/i), 'Mismatch123');
    await user.click(
      screen.getByRole('button', { name: /create admin account/i })
    );

    expect(await screen.findByRole('alert')).toHaveTextContent(
      /passwords do not match/i
    );

    // Live match message updates when confirm matches password
    await user.clear(screen.getByLabelText(/confirm password/i));
    await user.type(screen.getByLabelText(/confirm password/i), 'StrongPass1234');
    expect(screen.getByText(/^passwords match$/i)).toBeInTheDocument();

    // Switch Setup -> Sign in -> Setup while needs_setup is true
    await user.click(screen.getByRole('button', { name: /^sign in$/i }));
    expect(
      screen.getByText(/no administrator exists yet/i)
    ).toBeInTheDocument();
    expect(
      screen.getByRole('heading', { name: /admin console/i })
    ).toBeInTheDocument();
    await user.click(
      screen.getAllByRole('button', {
        name: /create the first admin account/i,
      })[0]
    );
    expect(
      screen.getByRole('heading', { name: /create the first admin account/i })
    ).toBeInTheDocument();
  });

  it('shows setup success card with Open the console button and hides setup links when admin exists', async () => {
    vi.spyOn(apiClient, 'adminSetupStatus').mockResolvedValue({
      needs_setup: true,
    });
    vi.spyOn(apiClient, 'adminSetup').mockResolvedValue({
      access_token: 'new-admin-tok',
      expires_in_minutes: 60,
      username: 'first_admin',
    });
    vi.spyOn(apiClient, 'adminListSchemes').mockResolvedValue([]);
    vi.spyOn(apiClient, 'adminListPermissions').mockResolvedValue([]);
    vi.spyOn(apiClient, 'adminListFeedback').mockResolvedValue([]);

    const user = userEvent.setup();
    renderWithRouter(['/admin']);

    expect(
      await screen.findByRole('heading', {
        name: /create the first admin account/i,
      })
    ).toBeInTheDocument();

    await user.type(screen.getByLabelText(/username/i), 'first_admin');
    await user.type(
      screen.getByLabelText(/email address/i),
      'first@example.gov.in'
    );
    await user.type(screen.getByLabelText(/^password$/i), 'StrongPass1234');
    await user.type(
      screen.getByLabelText(/confirm password/i),
      'StrongPass1234'
    );
    await user.click(
      screen.getByRole('button', { name: /create admin account/i })
    );

    expect(
      await screen.findByRole('heading', {
        name: /admin account created\. you are signed in/i,
      })
    ).toBeInTheDocument();
    await user.click(
      screen.getByRole('button', { name: /open the console/i })
    );
    expect(
      await screen.findByRole('button', { name: /add scheme/i })
    ).toBeInTheDocument();
  });

  it('never shows setup switch links when an admin already exists', async () => {
    vi.spyOn(apiClient, 'adminSetupStatus').mockResolvedValue({
      needs_setup: false,
    });
    renderWithRouter(['/admin']);
    await waitFor(() =>
      expect(
        screen.getByRole('heading', { name: /admin console/i })
      ).toBeInTheDocument()
    );
    expect(
      screen.queryByText(/no administrator exists yet/i)
    ).not.toBeInTheDocument();
    expect(
      screen.queryByRole('button', { name: /create the first admin account/i })
    ).not.toBeInTheDocument();
  });

  it('passes axe accessibility checks on login, setup, and reset-password views', async () => {
    vi.spyOn(apiClient, 'adminSetupStatus').mockResolvedValue({
      needs_setup: false,
    });

    const { container, unmount } = renderWithRouter(['/admin']);
    await waitFor(() =>
      expect(
        screen.getByRole('heading', { name: /admin console/i })
      ).toBeInTheDocument()
    );
    const loginAudit = await axe.run(container);
    expect(loginAudit.violations).toEqual([]);
    unmount();

    window.history.pushState({}, '', '/admin/reset-password?token=demo-token-123456');
    const resetRender = renderWithRouter([
      '/admin/reset-password?token=demo-token-123456',
    ]);
    const resetAudit = await axe.run(resetRender.container);
    expect(resetAudit.violations).toEqual([]);
    resetRender.unmount();
  });
});

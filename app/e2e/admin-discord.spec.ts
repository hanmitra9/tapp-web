import { expect, test } from '@playwright/test';
import { signedInCreator, UID } from './mock';

// Admin → Pengumuman → Discord: save the channel webhook, send a test, post an active campaign (Supabase mocked).
test.beforeEach(async ({}, info) => { test.skip(info.project.name === 'phone', 'admin flows run once, on desktop'); });

test('admin connects Discord and posts a campaign', async ({ page }) => {
  let status = { connected: false, enabled: true, mention_all: false, webhook_hint: null as string | null, last_sent_at: null, last_status: null, last_error: null,
    campaigns: [{ id: 'c1', title: 'TAPP Mega Campaign', posted_at: null as string | null }] };
  const calls: [string, unknown][] = [];
  await signedInCreator(page, { profiles: { id: UID, full_name: 'Admin TAPP', role: 'admin' }, admin_announcements: [] }, { aal: 'aal2' });
  await page.route('**/rest/v1/rpc/admin_discord_status', (r) => r.fulfill({ json: status }));
  await page.route('**/rest/v1/rpc/admin_set_discord', async (r) => { calls.push(['set', r.request().postDataJSON()]);
    status = { ...status, connected: true, webhook_hint: '…abc123' }; await r.fulfill({ json: status }); });
  await page.route('**/rest/v1/rpc/admin_discord_test', async (r) => { calls.push(['test', null]); await r.fulfill({ json: 1 }); });
  await page.route('**/rest/v1/rpc/admin_discord_post_campaign', async (r) => { calls.push(['post', r.request().postDataJSON()]);
    status = { ...status, campaigns: [{ ...status.campaigns[0]!, posted_at: new Date().toISOString() }] }; await r.fulfill({ json: 2 }); });

  await page.goto('/admin/announcements');
  // Two Discord cards on the page (campaign + #payout recap): work inside the campaign one.
  const card = page.locator('.card').filter({ has: page.getByRole('heading', { name: 'Discord', exact: true }) });
  await expect(card.getByText('Belum terhubung')).toBeVisible();
  await card.getByLabel(/Webhook URL/).fill('https://discord.com/api/webhooks/1/abc123');
  await card.getByRole('button', { name: 'Simpan webhook' }).click();
  await expect(card.getByText('Terhubung', { exact: true })).toBeVisible();
  await card.getByRole('button', { name: 'Kirim tes' }).click();
  await expect(page.getByText(/Pesan tes dikirim/)).toBeVisible();
  await page.getByRole('button', { name: 'Kirim sekarang' }).click();
  await expect(page.getByText(/dikirim ke Discord/)).toBeVisible();
  expect(calls).toEqual([['set', { p_url: 'https://discord.com/api/webhooks/1/abc123', p_enabled: true, p_mention_all: null }], ['test', null], ['post', { p_campaign_id: 'c1' }]]);
});

test('admin connects the #payout channel and sends today\'s recap', async ({ page }) => {
  let status = { connected: false, enabled: true, webhook_hint: null as string | null, last_sent_at: null, last_status: null, last_error: null,
    today: { views: 12500, clips: 3, creators: 2, earned: 37500 } };
  const calls: [string, unknown][] = [];
  await signedInCreator(page, { profiles: { id: UID, full_name: 'Admin TAPP', role: 'admin' }, admin_announcements: [] }, { aal: 'aal2' });
  await page.route('**/rest/v1/rpc/admin_discord_payout_status', (r) => r.fulfill({ json: status }));
  await page.route('**/rest/v1/rpc/admin_set_discord_payout', async (r) => { calls.push(['set', r.request().postDataJSON()]);
    status = { ...status, connected: true, webhook_hint: '…xyz789' }; await r.fulfill({ json: status }); });
  await page.route('**/rest/v1/rpc/admin_discord_payout_test', async (r) => { calls.push(['test', null]); await r.fulfill({ json: 1 }); });

  await page.goto('/admin/announcements');
  const card = page.locator('.card').filter({ has: page.getByRole('heading', { name: /Rekap payout/ }) });
  await expect(card.getByText(/12\.500 views · 3 klip · 2 creator/)).toBeVisible();
  await card.getByLabel(/Webhook URL #payout/).fill('https://discord.com/api/webhooks/2/xyz789');
  await card.getByRole('button', { name: 'Simpan webhook' }).click();
  await expect(card.getByText('Terhubung', { exact: true })).toBeVisible();
  await card.getByRole('button', { name: /Kirim rekap/ }).click();
  expect(calls[0]).toEqual(['set', { p_url: 'https://discord.com/api/webhooks/2/xyz789', p_enabled: true }]);
  await expect.poll(() => calls.length).toBe(2);
});

import { expect, test } from '@playwright/test';
import { signedInCreator, UID } from './mock';

// Brief report (0109): every clip judged against each brief point; admins see failures first (Supabase mocked).
const SUB = {
  id: 's1', campaign_id: 'c1', creator_id: UID, platform: 'tiktok', post_url: 'https://www.tiktok.com/@rani/video/1', published_at: '2026-10-01T00:00:00Z',
  caption: null, screenshot_path: null, status: 'pending_review', review_reason: null, reviewed_at: null, content_state: 'live', qualified_views: 0, earned: 0,
  last_metrics_at: null, created_at: '2026-10-01T00:00:00Z', campaign_title: 'TAPP Talks', campaign_status: 'active', cpm: 3000, min_views_to_qualify: 1000,
  max_earning_per_submission: null, budget: 5000000, campaign_earned: 0, budget_override: false, submission_deadline: null, brand_name: 'TAPP',
  creator_name: 'Rani Putri', creator_username: 'rani', creator_status: 'active', creator_tier: 'new', account_handle: 'rani', account_followers: 1200,
  creator_approved: 1, creator_rejected: 0, latest_metric_id: null, views: null, likes: null, comments: null, shares: null, saves: null,
  metrics_captured_at: null, metric_count: 0, auto_hold_reason: null, auto_hold_at: null,
};
const BRIEF = {
  submission_id: 's1', campaign_id: 'c1', verdict: 'fail', watched: true, attempts: 1, error: null, checked_at: new Date().toISOString(),
  summary: 'Klip memakai konten TAPP Talks, tapi tidak menyebut TAPP dan tanpa subtitle.',
  items: [
    { rule: 'Hashtag #tappcreators di caption', kind: 'meta', verdict: 'ok', reason: 'Ada di caption.' },
    { rule: 'Tambahkan subtitle atau teks supaya mudah diikuti', kind: 'do', verdict: 'fail', reason: 'Tidak ada subtitle dari awal sampai akhir.' },
    { rule: 'Beli views, likes, atau komentar', kind: 'dont', verdict: 'unsure', reason: 'Tidak bisa dipastikan dari video.' },
  ],
};

test.beforeEach(async ({ page }, info) => {
  test.skip(info.project.name === 'phone', 'admin flows run once, on desktop');
  await signedInCreator(page, { profiles: { id: UID, full_name: 'Admin TAPP', role: 'admin' }, admin_submissions: [SUB], submission_brief_checks: [BRIEF],
    admin_campaigns: [{ id: 'c1', title: 'TAPP Talks', status: 'active' }] }, { aal: 'aal2' });
});

test('brief report lists violations with the reason and opens the submission', async ({ page }) => {
  await page.goto('/admin/brief');
  await expect(page.getByRole('heading', { name: 'Laporan brief' })).toBeVisible();
  await expect(page.getByText('@rani')).toBeVisible();
  await expect(page.getByText('Melanggar brief · 1').first()).toBeVisible();
  await page.getByRole('button', { name: 'Lihat 1 pelanggaran + 1 perlu dicek' }).click();
  await expect(page.getByText('Tidak ada subtitle dari awal sampai akhir.')).toBeVisible();
  await expect(page.getByText('Ada di caption.')).toHaveCount(0);   // only issues in the report
  await page.getByRole('link', { name: 'Buka submission' }).click();
  await expect(page).toHaveURL(/\/admin\/submissions\?q=review&id=s1/);
  await expect(page.getByRole('heading', { name: 'Cek brief' })).toBeVisible();
  await expect(page.getByText('Ada di caption.')).toBeVisible();
});

test('admin re-checks the brief of one clip', async ({ page }) => {
  let called = 0;
  await page.route('**/functions/v1/brief-check', async (r) => { called++; await r.fulfill({ json: { ...BRIEF, verdict: 'pass', summary: 'Sesuai semua poin.', items: [BRIEF.items[0]] } }); });
  await page.goto('/admin/submissions?q=review&id=s1');
  await page.getByRole('button', { name: 'Cek ulang brief' }).click();
  await expect(page.getByText('Sesuai semua poin.')).toBeVisible();
  await expect(page.getByText('Sesuai brief').first()).toBeVisible();
  expect(called).toBe(1);
});

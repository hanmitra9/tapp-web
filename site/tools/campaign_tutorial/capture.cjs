const { chromium } = require('playwright');
const OUT = (process.argv[2] || __dirname + '/shots') + '/';
const REF = 'njffqsbddzztfxxbavpp', UID = '00000000-0000-0000-0000-0000000000c1';
const CID = '308cef5f-67bb-4685-919f-1d20e86fadff', DAY = 864e5, now = Date.now();
const b64 = (o) => Buffer.from(JSON.stringify(o)).toString('base64url');
const token = `${b64({ alg: 'HS256', typ: 'JWT' })}.${b64({ sub: UID, role: 'authenticated', aal: 'aal1', exp: Math.floor(now / 1000) + 3600 })}.sig`;
const user = { id: UID, aud: 'authenticated', role: 'authenticated', email: 'kreator@example.com', app_metadata: {}, user_metadata: {}, created_at: '2026-01-01T00:00:00Z' };
const DESC = 'Campaign resmi TAPP. Ambil video di bagian Konten sumber, potong jadi klip 9:16 yang menarik, posting di TikTok, Instagram Reels, atau YouTube Shorts dari akun yang sudah terhubung, lalu submit link-nya di TAPP.';
const base = { id: CID, title: 'TAPP Mega Campaign', objective: 'Kenalkan TAPP ke creator dan penonton short-form lewat klip dari video resmi TAPP.', description: DESC,
  category: 'entertainment', content_type: 'clipping', status: 'active', cpm: 3000, budget: 5000000, remaining: 4200000, min_views_to_qualify: 5000,
  max_earning_per_submission: 300000, starts_at: new Date(now - 3 * DAY).toISOString(), ends_at: null, submission_deadline: null,
  guidelines_do: ['Format vertikal 9:16, durasi 15–90 detik', 'Hook kuat di 3 detik pertama', 'Tambahkan subtitle atau teks supaya mudah diikuti', 'Sebut TAPP dan ajak penonton daftar di tappcreators.com', 'Caption: mention @tappcreators dan pakai #tappcreators'],
  guidelines_dont: ['Repost video orang lain atau klip kreator lain', 'Beli views, likes, atau komentar', 'Pakai musik atau konten yang melanggar hak cipta', 'Hapus atau privat postingan sebelum views dihitung'],
  terms: 'Bayaran masuk saldo setelah views lolos verifikasi dan bisa ditarik setelah masa tahan 7 hari.',
  brand: { name: 'TAPP', logo_url: 'http://localhost:4173/assets/tapp-mark.png', website: 'https://tappcreators.com' }, platforms: ['tiktok', 'instagram', 'youtube'], rules: [], creators_joined: 12, join_block: null };
const feedItem = { id: CID, title: base.title, category: base.category, content_type: 'clipping', brand_name: 'TAPP', brand_logo: base.brand.logo_url, platforms: base.platforms,
  cpm: 3000, budget: 5000000, remaining: 4200000, min_views_to_qualify: 5000, submission_deadline: null, ends_at: null, created_at: base.starts_at, joined: false, match_score: 90, match_reasons: [] };
const TIKTOK = { id: 'p1', platform: 'tiktok', handle: 'rani.clips', profile_url: null, followers: 1200, verified_at: '2026-09-01T00:00:00Z', bio_code: null, bio_status: 'verified', bio_note: null };
const sub = (id, status, qv, earned, ago) => ({ id, campaign_id: CID, campaign_title: base.title, brand_name: 'TAPP', campaign_status: 'active', platform: 'tiktok',
  post_url: 'https://www.tiktok.com/@rani.clips/video/73000000000000000' + id.slice(-2), published_at: new Date(now - ago * DAY).toISOString(), caption: null, screenshot_path: null,
  status, review_reason: null, reviewed_at: null, content_state: 'live', qualified_views: qv, earned, raw_views: qv ? qv + 800 : null, last_metrics_at: new Date().toISOString(), created_at: new Date(now - ago * DAY).toISOString() });

function data(joined) {
  return {
    profiles: { id: UID, full_name: 'Rani Putri', username: 'rani', role: 'creator', avatar_url: null, country: 'ID' },
    creator_profiles: { status: 'active', status_reason: null, onboarding_completed_at: '2026-01-01T00:00:00Z', tier: 'new', main_platform: 'tiktok', niches: [], content_categories: [], content_style: null, audience: {}, experience_level: null, reliability_score: 90 },
    creator_platforms: [TIKTOK], app_settings: null,
    campaign_feed: [{ ...feedItem, joined }], campaign_participation: [{ campaign_id: CID, creators_joined: 12, initials: ['A', 'D', 'B', 'F'] }],
    get_campaign: { ...base, membership: joined ? { status: 'joined', joined_at: new Date(now - DAY).toISOString() } : null },
    campaign_assets: joined ? [{ id: 'a1', kind: 'link', title: 'Bahan editing TAPP (Google Drive)', url: 'https://drive.google.com/drive/folders/x', storage_path: null }] : [],
    my_submissions: joined === 'subs' ? [sub('s1', 'pending_review', 0, 0, 0.1)] : [],
    campaign_creators: joined ? [{ id: 'cc1', status: 'joined', joined_at: new Date(now - DAY).toISOString(), campaign: { id: CID, title: base.title, status: 'active', cpm: 3000, submission_deadline: null, brand: { name: 'TAPP' } } }] : [],
    join_campaign: null, creator_home: { available: 0, active: 1, qualified_views: 0, total_earned: 0 },
  };
}
async function shot(br, name, url, joined, act) {
  const ctx = await br.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true });
  const page = await ctx.newPage();
  await page.addInitScript(({ k, v }) => { localStorage.setItem(k, v); localStorage.setItem('tapp:community:discord', '1'); },
    { k: `sb-${REF}-auth-token`, v: JSON.stringify({ access_token: token, refresh_token: 'r', token_type: 'bearer', expires_in: 3600, expires_at: Math.floor(now / 1000) + 3600, user }) });
  const d = data(joined);
  await page.route('**/auth/v1/**', (r) => r.fulfill({ json: user }));
  await page.route('**/rest/v1/**', (r) => {
    const u = new URL(r.request().url()); const n = u.pathname.split('/rest/v1/')[1].replace(/^rpc\//, '');
    const single = (r.request().headers()['accept'] ?? '').includes('vnd.pgrst.object');
    const v = n in d ? d[n] : [];
    if (single && Array.isArray(v)) return r.fulfill({ json: v[0] ?? null });
    return r.fulfill({ json: v });
  });
  await page.route('**/storage/v1/**', (r) => r.fulfill({ json: [] }));
  await page.route(/posthog|i\.posthog/, (r) => r.abort());
  await page.goto('http://localhost:4173' + url); await page.waitForTimeout(2500);
  if (act) await act(page);
  await page.screenshot({ path: OUT + name + '.png' });
  await ctx.close();
}
(async () => {
  require('fs').mkdirSync(OUT, { recursive: true });
  const br = await chromium.launch();
  await shot(br, '1-feed', '/dashboard/campaigns', false);
  await shot(br, '2-detail', `/campaign/${CID}`, false);
  await shot(br, '2b-guide', `/campaign/${CID}`, true, async (p) => {
    const el = p.getByText('Hook kuat di 3 detik pertama').first();
    await el.scrollIntoViewIfNeeded().catch(() => {}); await p.mouse.wheel(0, 120); await p.waitForTimeout(600);
  });
  await shot(br, '3b-panduan', `/campaign/${CID}`, true, async (p) => {
    await p.getByText('Panduan membuat video').first().click().catch(() => {}); await p.waitForTimeout(900);
  });
  await shot(br, '3-joined', `/campaign/${CID}`, true);
  await shot(br, '4-take', `/take/${CID}`, true, async (p) => {
    await p.getByPlaceholder(/tiktok/).first().fill('https://www.tiktok.com/@rani.clips/video/7300000000000000001').catch(() => {});
    await p.getByRole('checkbox').first().click().catch(() => {}); await p.waitForTimeout(500);
  });
  await shot(br, '5-submit', `/submit/${CID}`, true, async (p) => {
    await p.getByLabel('Link postingan').fill('https://www.tiktok.com/@rani.clips/video/7300000000000000001').catch(() => {});
    await p.getByRole('checkbox').first().click().catch(() => {}); await p.waitForTimeout(500);
  });
  await shot(br, '6-activity', '/dashboard/activity', 'subs');
  await br.close();
})();

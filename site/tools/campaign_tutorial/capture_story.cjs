const { chromium } = require('playwright');
const OUT = (process.argv[2] || __dirname + '/story-shots') + '/';
const THUMBS = process.argv[3];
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


const IG = (v) => ({ id: 'p2', platform: 'instagram', handle: 'rani.clips', profile_url: 'https://instagram.com/rani.clips', followers: 3400,
  verified_at: v ? '2026-12-10T00:00:00Z' : null, bio_code: v ? null : 'TAPP-7K2QXM', bio_status: v ? 'verified' : 'code_issued', bio_note: null });
const CAPS = ['TAPP Mega Campaign: clip #1', 'Kenalan sama TAPP', 'Dibayar dari views? Cek ini', 'Cara gabung TAPP', 'TAPP Mega Campaign: clip #2', 'Clip di TikTok, Reels, Shorts'];
const VIDEOS = CAPS.map((c, i) => ({ platform: 'instagram', url: `https://www.instagram.com/reel/DQx${i}AbCdEf/`, thumb: `https://thumbs.tapp.test/t${i + 1}.jpg`,
  caption: c, author: 'rani.clips', views: [12400, 8100, 23900, 5300, 3100, 1800][i], likes: [980, 610, 2100, 410, 220, 130][i], comments: [41, 22, 96, 18, 9, 4][i],
  posted_at: new Date(now - (i * 0.25 + 0.1) * DAY).toISOString() }));
const subs = [sub('s1', 'pending_review', 0, 0, 0.1), sub('s2', 'approved', 0, 0, 1), sub('s3', 'rejected', 0, 0, 2)];
subs[0].platform = subs[1].platform = 'instagram';
subs[0].post_url = VIDEOS[0].url; subs[1].post_url = VIDEOS[2].url;
subs[2].review_reason = 'Video diposting sebelum bergabung.';

function data(joined, accounts) {
  return {
    profiles: { id: UID, full_name: 'Rani Putri', username: 'rani', role: 'creator', avatar_url: null, country: 'ID' },
    creator_profiles: { status: 'active', status_reason: null, onboarding_completed_at: '2026-01-01T00:00:00Z', tier: 'new', main_platform: 'instagram', niches: [], content_categories: [], content_style: null, audience: {}, experience_level: null, reliability_score: 90 },
    creator_platforms: accounts, app_settings: null,
    campaign_feed: [{ ...feedItem, joined: !!joined }], campaign_participation: [{ campaign_id: CID, creators_joined: 12, initials: ['A', 'D', 'B', 'F'] }],
    get_campaign: { ...base, membership: joined ? { status: 'joined', joined_at: new Date(now - 2 * DAY).toISOString() } : null },
    campaign_assets: joined ? [{ id: 'a1', kind: 'link', title: 'Bahan editing TAPP (Google Drive)', url: 'https://drive.google.com/drive/folders/x', storage_path: null }] : [],
    my_submissions: joined === 'subs' ? subs : [],
    campaign_creators: joined ? [{ id: 'cc1', status: 'joined', joined_at: new Date(now - DAY).toISOString(), campaign: { id: CID, title: base.title, status: 'active', cpm: 3000, submission_deadline: null, brand: { name: 'TAPP' } } }] : [],
    join_campaign: null, submit_content: { id: 'new1' }, issue_bio_code: { code: 'TAPP-7K2QXM', status: 'code_issued' },
    creator_home: { available: 0, active: 1, qualified_views: 0, total_earned: 0 },
  };
}
const BOXES = {};
// hl: returns the locator of the element shown enlarged next to the phone; its box (CSS px) goes to boxes.json.
async function shot(br, name, url, joined, accounts, act, hl) {
  const ctx = await br.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true });
  const page = await ctx.newPage();
  await page.addInitScript(({ k, v }) => { localStorage.setItem(k, v); localStorage.setItem('tapp:community:discord', '1'); localStorage.setItem('tapp:guide:308cef5f-67bb-4685-919f-1d20e86fadff', '1'); },
    { k: `sb-${REF}-auth-token`, v: JSON.stringify({ access_token: token, refresh_token: 'r', token_type: 'bearer', expires_in: 3600, expires_at: Math.floor(now / 1000) + 3600, user }) });
  const d = data(joined, accounts);
  await page.route('**/auth/v1/**', (r) => r.fulfill({ json: user }));
  await page.route('**/rest/v1/**', (r) => {
    const u = new URL(r.request().url()); const n = u.pathname.split('/rest/v1/')[1].replace(/^rpc\//, '');
    const single = (r.request().headers()['accept'] ?? '').includes('vnd.pgrst.object');
    const v = n in d ? d[n] : [];
    if (single && Array.isArray(v)) return r.fulfill({ json: v[0] ?? null });
    return r.fulfill({ json: v });
  });
  // Later routes win in Playwright, so the catch-all goes first.
  await page.route('**/functions/v1/**', (r) => r.fulfill({ json: {} }));
  await page.route('**/functions/v1/my-videos', (r) => {
    const b = r.request().postDataJSON() ?? {};
    return r.fulfill({ json: b.url ? { video: VIDEOS.find((v) => v.url === b.url) ?? null } : { supported: true, videos: VIDEOS.slice(0, 1) } });   // one clip, TAPP Mega cover
  });
  let nCheck = 0;
  await page.route('**/functions/v1/submission-check', (r) => r.fulfill({ json: { submission_id: 'new1', status: 'ok', author: 'rani.clips', ...[{ views: 12400, likes: 980 }, { views: 23900, likes: 2100 }][nCheck++ % 2], comments: 41, shares: null, note: null, checked_at: new Date().toISOString() } }));
  await page.route('https://thumbs.tapp.test/**', (r) => r.fulfill({ path: THUMBS + '/' + new URL(r.request().url()).pathname.slice(1), contentType: 'image/jpeg' }));
  await page.route('**/storage/v1/**', (r) => r.fulfill({ json: [] }));
  await page.route(/posthog|i\.posthog/, (r) => r.abort());
  await page.goto('http://localhost:4173' + url); await page.waitForTimeout(2500);
  if (act) await act(page).catch((e) => console.log(name, e.message.split('\n')[0]));
  // Public material shows no money amounts: blur any Rp figure on screen.
  await page.evaluate(() => {
    const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (let n; (n = w.nextNode());) if (/Rp\s?[\d.]/.test(n.textContent)) n.parentElement.style.filter = 'blur(7px)';
  });
  await page.screenshot({ path: OUT + name + '.png' });
  if (hl) { const h = await hl(page); BOXES[name] = h && h.boundingBox ? await h.boundingBox().catch(() => null) : h; }
  await ctx.close();
}
const btn = (name) => (p) => p.getByRole('button', { name }).last();
(async () => {
  require('fs').mkdirSync(OUT, { recursive: true });
  const br = await chromium.launch();
  await shot(br, '1-feed', '/dashboard/campaigns', false, [TIKTOK], null, btn('Ikut campaign'));
  await shot(br, '2-detail', `/campaign/${CID}`, false, [TIKTOK], null, btn('Ambil Campaign'));
  await shot(br, '3-akun', `/take/${CID}`, false, [IG(false), TIKTOK], null, btn('Gabung & Lanjut'));
  await shot(br, '4-verif', `/take/${CID}`, false, [IG(false)], async (p) => {
    await p.getByText('Selanjutnya').last().click(); await p.waitForTimeout(1200);
  }, (p) => p.getByRole('button', { name: /Salin kode/ }));
  await shot(br, '5-workspace', `/workspace/${CID}`, true, [IG(true)], async (p) => {
    await p.getByText('Konten sumber', { exact: true }).first().evaluate((el) => el.scrollIntoView({ block: 'center' })); await p.waitForTimeout(500);
  }, (p) => p.getByText('Bahan editing TAPP (Google Drive)').locator('xpath=ancestor::*[@role="button" or @role="link"][1]'));
  const pick = async (p) => {
    await p.getByText(CAPS[0]).first().click(); await p.waitForTimeout(300);
    await p.getByText('Pilih Video', { exact: true }).first().evaluate((el) => el.scrollIntoView({ block: 'start' })); await p.waitForTimeout(400);
  };
  await shot(br, '6-video', `/take/${CID}`, true, [IG(true)], async (p) => {
    await pick(p);
    await p.getByText('Video milikku, publik, dan sesuai brief.').click();
    await p.getByText(/^Submit 1 Video$/).evaluate((el) => el.scrollIntoView({ block: 'end' })); await p.mouse.wheel(0, 90); await p.waitForTimeout(500);
  }, btn('Submit 1 Video'));
  await shot(br, '7-done', `/take/${CID}`, true, [IG(true)], async (p) => {
    await pick(p);
    await p.getByText('Video milikku, publik, dan sesuai brief.').click();
    await p.getByText(/^Submit 1 Video$/).click(); await p.waitForTimeout(2000);
  }, (p) => p.getByText('Link terverifikasi').first().locator('xpath=ancestor::div[2]'));
  await shot(br, '8-status', '/dashboard/activity', 'subs', [IG(true)], null, async (p) => {   // the status summary tile: from the first step icon to the last label, plus padding
    const a = await p.getByText('Direview', { exact: true }).first().boundingBox(), b = await p.getByText('Masuk saldo', { exact: true }).first().boundingBox();
    return { x: 24, y: a.y - 86, width: 342, height: b.y + b.height - a.y + 104 };
  });
  require('fs').writeFileSync(OUT + 'boxes.json', JSON.stringify(BOXES, null, 1));
  await br.close();
})();

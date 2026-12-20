import { test, expect } from '@playwright/test';
import { readFileSync } from 'node:fs';

const readJson = name => JSON.parse(readFileSync(new URL('../src/i18n/' + name + '.json', import.meta.url), 'utf8').replace(/^\uFEFF/, ''));
const languages = readJson('languages');
const english = readJson('en');
const png = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jcr0AAAAASUVORK5CYII=', 'base64');
const detection = { success: true, model_version: 'M1.13-yolov8n', total_detections: 0, detections: [], annotated_image: 'data:image/png;base64,' + png.toString('base64') };

async function mockApi(page, capture = () => {}) {
  await page.route('**/api/**', async route => {
    const path = new URL(route.request().url()).pathname;
    if (path === '/api/v1/auth/me') return route.fulfill({ status: 401, json: { detail: 'Authentication credentials were not provided.' } });
    if (path === '/api/v1/detection/predict') {
      capture(route.request());
      return route.fulfill({ json: detection });
    }
    return route.fulfill({ json: [] });
  });
}

test('each locale has every catalog key, restores after navigation, and renders native text on mobile', async ({ page }) => {
  await mockApi(page);
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/');
  await expect(page.locator('header .website-language select')).toBeVisible();
  for (const { code } of languages) {
    const catalog = readJson(code);
    expect(Object.keys(catalog).sort()).toEqual(Object.keys(english).sort());
    const selector = page.locator('.website-language select');
    await selector.selectOption(code);
    await expect(page.locator('html')).toHaveAttribute('lang', code === 'mni' ? 'mni-Mtei' : code);
    await expect(page.locator('header nav a[href="/"]')).toHaveText(catalog.Home);
    await expect(page.locator('html')).toHaveAttribute('dir', ['ur','ks','sd'].includes(code) ? 'rtl' : 'ltr');
    await page.locator('header nav a[href="/report"]').click();
    await expect(page.locator('#workspace-title')).toHaveText(catalog['Report a civic issue']);
    await expect(page.getByRole('button', { name: catalog['Capture using camera'], exact: true })).toBeVisible();
    await page.evaluate(() => document.fonts.ready);
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), code + ' report overflow').toBe(true);
    await page.locator('header nav a[href="/"]').click();
    await expect(page.locator('.civic-hero')).toBeVisible();
    await page.evaluate(() => document.fonts.ready);
    await expect(page.locator('header nav a[href="/"]')).toHaveText(catalog.Home);
    const overflow = await page.evaluate(() => ({ width: document.documentElement.scrollWidth, viewport: innerWidth, elements: [...document.querySelectorAll("body *")].filter(e => e.getBoundingClientRect().right > innerWidth + 1 && e.getBoundingClientRect().width > 1).slice(0,5).map(e => e.className) }));
    expect(overflow.width, code + " " + JSON.stringify(overflow)).toBeLessThanOrEqual(overflow.viewport + 1);
  }
  await page.reload();
  await expect(page.locator('.website-language select')).toHaveValue(languages.at(-1).code);
});

test('camera and upload share the predict request; capture, retake, cancel and navigation stop the stream', async ({ page }) => {
  const requests = [];
  await mockApi(page, request => requests.push(request));
  await page.addInitScript(() => {
    const get = navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);
    window.testStreams = [];
    navigator.mediaDevices.getUserMedia = async constraints => {
      window.lastCameraConstraints = constraints;
      const stream = await get(constraints);
      window.testStreams.push(stream);
      return stream;
    };
  });
  await page.goto('/report');
  await page.locator('#image-upload').setInputFiles({ name: 'test.png', mimeType: 'image/png', buffer: png });
  await page.getByRole('button', { name: 'Analyze image' }).click();
  await expect.poll(() => requests.length).toBe(1);
  const open = page.getByRole('button', { name: 'Capture using camera' });
  await open.click();
  const shutter = page.getByRole('button', { name: 'Capture photo', exact: true });
  await expect(shutter).toBeEnabled();
  expect(await page.evaluate(() => window.lastCameraConstraints.video.facingMode.ideal)).toBe('environment');
  await shutter.click();
  await expect(page.getByAltText('Captured photograph')).toBeVisible();
  expect(requests).toHaveLength(1);
  await expect.poll(() => page.evaluate(() => window.testStreams.every(s => s.getTracks().every(t => t.readyState === 'ended')))).toBe(true);
  await page.getByRole('button', { name: 'Retake' }).click();
  await expect(shutter).toBeEnabled();
  await shutter.click();
  await page.getByRole('button', { name: 'Confirm and inspect' }).click();
  await expect.poll(() => requests.length).toBe(2);
  for (const request of requests) {
    expect(new URL(request.url()).pathname).toBe('/api/v1/detection/predict');
    expect(request.method()).toBe('POST');
    expect(request.headers()['content-type']).toContain('multipart/form-data');
    expect(request.postDataBuffer().includes(Buffer.from('name="file"'))).toBe(true);
  }
  await open.click();
  await expect(shutter).toBeEnabled();
  await page.getByRole('button', { name: 'Cancel', exact: true }).click();
  await expect.poll(() => page.evaluate(() => window.testStreams.every(s => s.getTracks().every(t => t.readyState === 'ended')))).toBe(true);
  await open.click();
  await expect(shutter).toBeEnabled();
  await page.locator('header nav a[href="/"]').click();
  await expect.poll(() => page.evaluate(() => window.testStreams.every(s => s.getTracks().every(t => t.readyState === 'ended')))).toBe(true);
});

for (const errorName of ['NotAllowedError', 'NotFoundError']) {
  test('camera ' + errorName + ' retains upload fallback', async ({ page }) => {
    await mockApi(page);
    await page.addInitScript(name => {
      navigator.mediaDevices.getUserMedia = () => Promise.reject(new DOMException('test', name));
    }, errorName);
    await page.goto('/report');
    await page.getByRole('button', { name: 'Capture using camera' }).click();
    await expect(page.locator('.camera-capture [role="alert"]')).toHaveText(errorName === 'NotAllowedError' ? 'Camera permission was denied. You can upload a photo instead.' : 'Camera unavailable. You can upload a photo instead.');
    await expect(page.locator('#image-upload')).toBeEnabled();
    await page.getByRole('button', { name: 'Cancel', exact: true }).click();
    await expect(page.locator('.camera-capture')).toHaveCount(0);
  });
}
test('profile locale restores after sign-in and changes persist through reload', async ({ page }) => {
  let user = { user_id: 'qa', email: 'language-qa@example.test', role: 'citizen', preferred_language: 'bn', full_name: 'Language QA', city: 'Test city', locality: 'Test area' };
  let signedIn = false;
  const updates = [];
  await page.route('**/api/**', async route => {
    const path = new URL(route.request().url()).pathname;
    if (path.endsWith('/auth/me')) {
      if (route.request().method() === 'PATCH') {
        const patch = route.request().postDataJSON();
        updates.push(patch.preferred_language);
        user = { ...user, ...patch };
      }
      return route.fulfill(signedIn ? { json: user } : { status: 401, json: { detail: 'Authentication credentials were not provided.' } });
    }
    if (path.endsWith('/auth/login')) {
      signedIn = true;
      return route.fulfill({ json: { user } });
    }
    if (path.endsWith('/cases/my')) return route.fulfill({ json: { items: [], total: 0, pages: 1 } });
    if (path.includes('/notifications')) return route.fulfill({ json: { items: [], unread_count: 0 } });
    return route.fulfill({ json: [] });
  });
  await page.goto('/login');
  await page.locator('.website-language select').selectOption('hi');
  const hindi = readJson('hi');
  await expect(page.locator('#auth-modal-title')).toHaveText(hindi['Citizen Sign In']);
  await page.locator('#auth-email').fill(user.email);
  await page.locator('#auth-password').fill('SyntheticTestPassword123!');
  await page.locator('form.auth-form button[type="submit"]').click();
  await expect(page.locator('.website-language select')).toHaveValue('bn');
  await expect(page.locator('header nav a[href="/"]')).toHaveText(readJson('bn').Home);
  await page.locator('.website-language select').selectOption('sat');
  await expect.poll(() => updates).toEqual(['sat']);
  await expect(page.locator('header nav a[href="/"]')).toHaveText(readJson('sat').Home);
  await page.reload();
  await expect(page.locator('.website-language select')).toHaveValue('sat');
  await expect(page.locator('header nav a[href="/"]')).toHaveText(readJson('sat').Home);
});

test('mobile camera switches when two devices are reported, and a network failure leaves the photo available for retry', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.route('**/api/**', async route => {
    const path = new URL(route.request().url()).pathname;
    if (path.endsWith('/auth/me')) return route.fulfill({ status: 401, json: {} });
    if (path.endsWith('/detection/predict')) return route.abort('failed');
    return route.fulfill({ json: [] });
  });
  await page.addInitScript(() => {
    const get = navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);
    window.testStreams = [];
    window.facingModes = [];
    navigator.mediaDevices.getUserMedia = async constraints => {
      window.facingModes.push(constraints.video.facingMode.ideal);
      const stream = await get(constraints);
      window.testStreams.push(stream);
      return stream;
    };
    navigator.mediaDevices.enumerateDevices = async () => [{ kind: 'videoinput' }, { kind: 'videoinput' }];
  });
  await page.goto('/report');
  await page.getByRole('button', { name: 'Capture using camera' }).click();
  await page.getByRole('button', { name: 'Switch camera' }).click();
  await expect.poll(() => page.evaluate(() => window.facingModes.at(-1))).toBe('user');
  await expect.poll(() => page.evaluate(() => window.testStreams[0]?.getTracks().every(t => t.readyState === 'ended'))).toBe(true);
  await page.getByRole('button', { name: 'Capture photo', exact: true }).click();
  await page.getByRole('button', { name: 'Confirm and inspect' }).click();
  await expect(page.locator('.upload-panel [role="alert"]')).toContainText('The backend could not be reached');
  await expect(page.getByAltText('Selected civic inspection')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Analyze image' })).toBeEnabled();
});

test('empty, unsupported, and corrupted files are rejected before calling inference', async ({ page }) => {
  const requests = [];
  await mockApi(page, request => requests.push(request));
  await page.goto('/report');
  const input = page.locator('#image-upload');
  await input.setInputFiles({name: 'unsupported.txt',mimeType:'text/plain',buffer:Buffer.from('bad')});
  await expect(page.locator('.upload-panel [role="alert"]')).toContainText('Choose a JPG');
  await input.setInputFiles({name:'empty.jpg',mimeType:'image/jpeg',buffer:Buffer.alloc(0)});
  await expect(page.locator('.upload-panel [role="alert"]')).toContainText('empty');
  await input.setInputFiles({name:'broken.jpg',mimeType:'image/jpeg',buffer:Buffer.from('not a jpeg')});
  await page.getByRole('button',{name:'Analyze image'}).click();
  await expect(page.locator('.upload-panel [role="alert"]')).toContainText('image could not be read');
  expect(requests).toHaveLength(0);
});

test('every locale renders public pages, account forms and the camera workflow', async ({ page }) => {
  test.setTimeout(240000);
  await mockApi(page);
  await page.setViewportSize({ width: 390, height: 844 });
  const routes = [
    ['/about', 'About CVKI'], ['/features', 'Features'], ['/technology', 'Technology'],
    ['/architecture', 'System architecture'], ['/help', 'Help with CVKI'], ['/privacy', 'Privacy'],
    ['/directory', 'Grievance directory'], ['/login', 'Sign in'], ['/signup', 'Create an account'],
  ];
  await page.goto('/');
  async function navigate(path) {
    await page.evaluate(url => {
      history.pushState(null, '', url);
      dispatchEvent(new PopStateEvent('popstate'));
    }, path);
  }
  for (const { code } of languages) {
    const catalog = readJson(code);
    await page.locator('.website-language select').selectOption(code);
    await expect(page.locator('header nav a[href="/"]')).toHaveText(catalog.Home);
    for (const [path, heading] of routes) {
      await navigate(path);
      await expect(page.locator('main h1').first(), `${code} ${path}`).toHaveText(catalog[heading]);
      await page.evaluate(() => document.fonts.ready);
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), `${code} ${path} overflow`).toBe(true);
    }
    await navigate('/report');
    await page.getByRole('button', { name: catalog['Capture using camera'], exact: true }).click();
    const capture = page.getByRole('button', { name: catalog['Capture photo'], exact: true });
    await expect(capture).toBeEnabled();
    await capture.click();
    await expect(page.getByAltText(catalog['Captured photograph'], { exact: true })).toBeVisible();
    await expect(page.getByRole('button', { name: catalog['Confirm and inspect'], exact: true })).toBeVisible();
    await page.locator('.camera-capture').getByRole('button', { name: catalog.Cancel, exact: true }).click();
  }
});

test('a disconnected camera releases its stream and preserves the upload fallback', async ({ page }) => {
  await mockApi(page);
  await page.addInitScript(() => {
    const get = navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);
    navigator.mediaDevices.getUserMedia = async constraints => {
      window.activeCamera = await get(constraints);
      return window.activeCamera;
    };
  });
  await page.goto('/report');
  await page.getByRole('button', { name: 'Capture using camera' }).click();
  await expect(page.getByRole('button', { name: 'Capture photo', exact: true })).toBeEnabled();
  await page.evaluate(() => window.activeCamera.getVideoTracks()[0].dispatchEvent(new Event('ended')));
  await expect(page.locator('.camera-capture [role="alert"]')).toHaveText('Camera unavailable. You can upload a photo instead.');
  await expect(page.getByRole('button', { name: 'Capture photo', exact: true })).toBeDisabled();
  expect(await page.evaluate(() => window.activeCamera.getTracks().every(track => track.readyState === 'ended'))).toBe(true);
  await expect(page.locator('#image-upload')).toBeEnabled();
});

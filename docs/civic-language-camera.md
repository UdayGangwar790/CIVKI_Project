# CVKI multilingual interface and camera capture

## Website language selection

The header selector offers English, Hindi, Assamese, Bengali, Bodo, Dogri, Gujarati, Kannada, Kashmiri, Konkani, Maithili, Malayalam, Manipuri (Meitei Mayek), Marathi, Nepali, Odia, Punjabi, Sanskrit, Santali (Ol Chiki), Sindhi, Tamil, Telugu, and Urdu. English is the default. Urdu, Sindhi, and Kashmiri use right-to-left layout. The interface uses locally bundled Noto script fonts.

React's `LanguageProvider` reads the preferences from browser storage and lazily loads the selected JSON resource. The resources are in `frontend/src/i18n/`. `en.json` defines the static interface catalog. Components call `useLanguage().t` for display strings. Unknown keys fall back to their original English text. The profile API accepts every selector locale and the existing Hinglish preference. The reporting form still supports English, Hindi, and Hinglish for generated complaint drafts. Users can enter their own complaint text in additional languages.

The 919 catalog keys have machine-generated translations, with previously authored Hindi and navigation strings retained. Bodo and Kashmiri use the AI4Bharat IndicTrans2 model through a publicly licensed ONNX export. Other languages use machine translation for public static interface labels. The runtime reads committed local JSON files, so translating the interface does not send citizen report data to a translation provider. All non-English entries carry a Beta label while native-language editorial review remains pending. The current coverage includes static interface strings across public, reporting, account, and staff components. Common case-created, duplicate, priority, and status-change notifications are localized using their stored metadata. Other free-form backend messages, report content, government names, and some dynamic labels may appear in their source language.

### Review checklist

- Check native civic terminology, grammar, and names of official authorities with fluent reviewers.
- Check each locale's homepage, registration, sign-in, dashboard, report workflow, directory, notification panel, and staff views.
- Check text wrapping, script shaping, fonts, numeric identifiers, and right-to-left direction on mobile and desktop.
- Check the translation of dynamic backend messages before removing the Beta marker.
- Add new static strings to the English catalog and corresponding locale files, preserving identifiers and user-entered data.

## Camera capture

On `/report`, choose **Capture using camera**. The browser requests access after this click. The component requests video only with a rear-facing preference, shows the live frame, captures a JPEG, and stops the stream as soon as the preview is created. The user can retake or cancel. The confirm action selects the captured `File` and calls the same `handleAnalyze` function used by uploaded images. Both use the `file` multipart field on `POST /api/v1/detection/predict`. The browser checks file size, format, decoding, and the 16-megapixel pilot limit. The server verifies the image and corrects EXIF orientation before passing RGB pixels to its existing provider.

The frozen M1.13 model continues to detect manholes, road signs, and waterlogging. Garbage and drains are available as manual reports using uploaded or captured evidence. The camera also closes when navigating away or hiding the tab during live preview. HTTPS is required in the hosted environment. Hardware access depends on browser permissions and device availability.

## Run and test

Install the frontend from `frontend/` with `npm ci`. Run `npm run build`, then `npx playwright install chromium` and `npm run test:e2e`. The test suite uses a simulated camera and mocked API responses for browser coverage. Set `CVKI_BROWSER_CHANNEL=chrome` to use an installed Google Chrome browser. Run `python -m pytest -q backend/tests/test_language_camera.py` from the repository root in the existing backend environment.

The browser suite covers every locale's catalog, navigation and mobile layout, persistence, authenticated preference updates, file and camera request equivalence, capture, retake, cancel, stream cleanup, permission denial, unavailable camera, camera switching, network failure, unsupported formats, and unreadable images. The backend suite checks every locale's profile schema and orientation handling through the shared endpoint. Physical cameras and native-speaker editorial review require separate field checks.

Translation model reference: [IndicTrans2](https://github.com/AI4Bharat/IndicTrans2) and [INT8 ONNX export](https://huggingface.co/hari31416/indictrans2-en-indic-dist-200M-ONNX-int8).

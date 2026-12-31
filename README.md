<p align="center">
  <img src="assets/readme/00-surface.svg" width="100%" alt="K-A-I, Krillion AI Assistant. A research ship lowers a pink cable into the sea.">
</p>

# K-A-I · Krillion AI Assistant

K-A-I is an always-on-top Windows overlay for [Krillion](https://krillion.io/). Select the question card, capture it, and review the text before asking for up to five uncommon answers.

**Screen capture and text recognition run locally.** You can try both without an API key. For a new question, clicking **Yes** sends the extracted text to OpenAI using your own key. The screenshot stays on your computer.

<p align="center">
  <a href="#run-on-windows"><img src="assets/readme/btn-run.svg" height="46" alt="Run on Windows"></a>
  <a href="#set-up-ai-answers"><img src="assets/readme/btn-ai.svg" height="46" alt="Set up AI answers"></a>
  <a href="#run-from-source"><img src="assets/readme/btn-source.svg" height="46" alt="Run from source"></a>
</p>

<img src="assets/readme/01-sunlight.svg" width="100%" alt="Sunlight zone, 40 metres. A shoal of fish swims in the shape of a down arrow.">

## Run on Windows

If you have the packaged build, you don't need to install Python or Tesseract. Look for `K-A-I-windows.zip` under **Releases** on GitHub. If a release isn't available yet, [run from source](#run-from-source).

1. Extract the entire ZIP to a folder you intend to keep.
2. Open the extracted `K-A-I` folder and double-click `K-A-I.exe`.
3. If prompted about a missing key, dismiss the message to try local OCR, or [set up AI answers](#set-up-ai-answers).

> [!TIP]
> **Want a desktop icon?** Right-click `K-A-I.exe` and select **Show more options → Send to → Desktop (create shortcut)**. Keep the executable beside its `_internal` folder. Moving the executable alone breaks the app.

<img src="assets/readme/02-twilight.svg" width="100%" alt="Twilight zone, 200 metres. A capture box is drawn around a glowing jellyfish.">

## Capture your first question

1. Open Krillion and wait for a question to appear. Move the overlay away from the card.
2. Click **Select Region** and choose the monitor showing the game.
3. Drag around the entire card, including the `PROMPT` heading and footer. Leave room for longer questions while keeping the depth scale and answer box outside the selection. Release to save, or press <kbd>Esc</kbd> to cancel.
4. Click **Capture Screen**. Check the full question, especially conditions in brackets.
5. Click **Yes** for suggestions or **No** to skip. If the text is wrong, skip it and capture again. **Close** exits the app.

The overlay remembers the region between launches. Reselect it if you move the browser or change its zoom. Repeating a question in the same session displays cached answers automatically without another API request.

<img src="assets/readme/03-midnight.svg" width="100%" alt="Midnight zone, 1,000 metres. An anglerfish carries a glowing key as its lure.">

## Set up AI answers

K-A-I doesn't include a shared key or credits. API charges go to the OpenAI project associated with your key.

1. Create a dedicated project on the [OpenAI API platform](https://platform.openai.com/) and configure [billing](https://platform.openai.com/settings/organization/billing/overview).
2. Open the project's **Limits** settings. Choose a monthly amount you are comfortable spending and set alerts. Enable **Enforce a hard limit** if you want requests blocked once tracked spending reaches that amount. Alerts alone allow requests to continue. Review [project limits](https://help.openai.com/en/articles/9186755-managing-projects-in-the-api-platform) and [automatic recharge settings](https://help.openai.com/en/articles/8264644-setting-up-and-managing-prepaid-api-billing).
3. [Create a project API key](https://platform.openai.com/api-keys). For a restricted key, allow write access to the Responses API.
4. Open PowerShell in the folder containing `K-A-I.exe`. For source installs, use the repository root. Run the following commands.

   ```powershell
   if (!(Test-Path .env)) { Copy-Item .env.example .env }
   notepad .env
   ```

5. Enter your key after the equals sign, save the file and restart the app.

   ```dotenv
   OPENAI_API_KEY=your_key_here
   ```

> [!CAUTION]
> **Keep your key private.** The local `.env` file stores it in plain text. Leave `.env.example` blank after the equals sign. Never commit `.env` or share a copy of your configured app folder.

The default session limit is **20 counted API responses**. The counter resets on restart and doesn't measure spending in dollars. Cached answers remain available after the limit is reached.

<img src="assets/readme/04-abyss.svg" width="100%" alt="Abyssal zone, 4,000 metres. Six bells on a siphonophore light up in sequence, one per pipeline stage.">

## How it works

| Stage | Implementation |
| --- | --- |
| Region selection | PySide6 maps the preview selection to MSS monitor coordinates and saves the region with QSettings. |
| Capture | MSS captures the selected rectangle on demand. The Windows build uses a temporary folder for OCR screenshots and removes it on normal exit. |
| Recognition | Tesseract groups words into blocks. The extractor uses the heading, footer and average word height to isolate multi-line prompts. |
| Recovery | If no blocks qualify, Pillow converts the image to grayscale and doubles its dimensions. A final Tesseract single-block pass uses `--psm 6` for prompts beginning with “Name”. |
| Answer generation | The OpenAI Responses API returns JSON. Python strips whitespace, rejects empty or non-text entries, removes case-insensitive duplicates and keeps up to five answers. |
| Cache | The app normalises question case and whitespace before checking the in-memory cache. Only nonempty answer lists are saved. |

> [!NOTE]
> K-A-I suggests answers and leaves submission to you. It has no access to Krillion's accepted-answer list or scoring data. A suggestion may be incorrect, rejected or more common than expected. Use it where assistance is permitted.

<img src="assets/readme/05-vents.svg" width="100%" alt="Vent field, 4,960 metres. Three hydrothermal chimneys smoke beside tube worms.">

## Run from source

The development setup used Windows, Python 3.13.1 and Tesseract with English language data. Install [Tesseract for Windows](https://github.com/UB-Mannheim/tesseract/wiki) and add its installation folder to your PATH. Open a fresh PowerShell terminal in the repository root.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
tesseract --list-langs
python kai_launcher.py
```

Check that `eng` appears in the language list. The launcher uses the custom icon and supports OCR-only startup. To run the overlay module directly during development, use `python -m src.overlay`. That route saves `krillion_capture.png` in the working directory.

### Tests

### Tests

Run the complete test suite from the repository root.

```powershell
python -m pytest -v
```

The project includes 36 automated tests covering:

- AI response validation and caching
- API request limits and usage tracking
- Screen capture input validation
- OCR question extraction
- Overlay functionality
- Region selection
- Pipeline integration

OCR test images are included in `tests/fixtures/`.

Tesseract with English language data is required for OCR tests.
API tests use mocked responses and do not consume API credits.

### Build the Windows ZIP

Run on Windows with the project virtual environment active and Tesseract installed.

```powershell
python -m pip install "pyinstaller>=6,<7"
python build_windows.py
```

The script builds a folder-based application, bundles Tesseract and English data, then checks startup, the icon and English language availability without making an API request. On success, it creates `dist/<timestamp>/K-A-I-windows.zip`. Distribute that ZIP before adding any personal credentials.

<img src="assets/readme/06-hadal.svg" width="100%" alt="Hadal zone, 6,900 metres. A shipwreck lies on the seabed under a blinking warning light.">

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| The EXE only opens in its original folder | Restore the full extracted folder and use a desktop shortcut. |
| Capture Screen is disabled | Select a region. Connecting or rearranging monitors can invalidate saved coordinates. |
| No question found | Check that the heading and full question are visible. Reselect the area if the browser moved. |
| The overlay reads the depth scale or its own answers | Narrow the selected area and move the overlay outside it. |
| Yes is disabled | Check the detected question, cache status and key setup. Confirm the filename is `.env`, not `.env.txt`. |
| The window pauses during OCR or generation | Processing currently runs on the UI thread. Wait for the result before capturing again. |

## Licence

K-A-I's original code is available under the [MIT licence](LICENSE). Third-party dependencies and assets retain their respective licences.

<img src="assets/readme/07-trench.svg" width="100%" alt="Trench floor, 10,935 metres. The cable ends at a small yellow submersible with its lights on.">

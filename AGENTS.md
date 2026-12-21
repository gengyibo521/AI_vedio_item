# AGENTS.md

AI video editing tool: Streamlit web app (Python) driven by MoviePy 2.x, Whisper, DashScope (Qwen), LangChain/Chroma RAG. Docs and UI are in Chinese; commit messages are Chinese one-liners.

## Run

```bash
pip install -r requirements.txt
streamlit run app/ui/main_app.py   # MUST run from repo root (cwd matters)
```

- `config/settings.py` defines `UPLOAD_FOLDER = "uploads"` / `EXPORT_FOLDER = "exports"` as **relative paths** — all file I/O assumes the repo root as working directory.
- There are **no tests, no lint/typecheck config**. Verify changes by running the Streamlit app and exercising the affected page.

## Architecture notes

- `app/` is the whole app: `core/` (engine: video_editor, subtitle_generator, content_filter, ppt_to_video, command_executor), `ai/` (nlp_parser, ppt_generator), `rag/`, `ui/`, `utils/`. `config/` is a sibling top-level package.
- Imports use repo-root packages (`from config.settings import ...`, `from app... import ...`). `app/ui/main_app.py` inserts the repo root into `sys.path` itself, so individual view modules cannot be run/imported standalone without replicating that.
- **New pages**: views live in `app/ui/views/` with a `render()` function and must be registered in the `page_renderers` dict in `main_app.py`. The `views/` directory name is deliberate — do NOT use Streamlit's auto-detected `pages/` mechanism.
- RAG runtime data lives in `app/data/` (`chroma_db/`, `chat_history/`, `rag_md5.txt`) — `app/rag/core/config.py` resolves its "PROJECT_ROOT" to `app/`, not the repo root.
- `VideoEditor`/`ClipCommandExecutor` (app/core/command_executor.py) is the single execution path for all clip operations; UI views should go through it.

## Gotchas

- **MoviePy 2.x API** (`requirements.txt` pins `moviepy>=2.0.0`): use `subclipped()`, `with_audio()`, `from moviepy import ...` style — NOT the 1.x `subclip()`/`set_audio()`.
- `app/core/subtitle_generator.py` burns subtitles via a **hardcoded local FFmpeg path** (`D:\myApp\ffmpeg\...`) — machine-specific, fails elsewhere.
- Whisper model is loaded on `SubtitleGenerator` init (large download/first-run cost); avoid instantiating it in code paths that don't need it.
- DashScope API key is hardcoded in `config/settings.py` and `app/rag/core/config.py` (the latter reads `DASHSCOPE_API_KEY` env var as fallback). Don't add new key copies; prefer the env var.
- `$null` in repo root is an empty 0-byte artifact (PowerShell redirect mistake) — ignore, don't treat as config.

## 商业计划书 (business plan) doc pipeline

Regenerate deliverable docx (from README, verified):
1. `cd 商业计划书/build && npm install`
2. Run `make_arch.py`, `make_charts.py`, `make_pain.py` to regenerate `fig_*.png`
3. `node generate.js` → `zcode_raw.docx`
4. Copy to parent as `妙剪智作_商业计划书.docx`, then `python postprocess.py <path>` to patch TOC/page-number fields in place.

## Related docs

- `README.md` — feature/phase history and doc pipeline
- `docs/论文/generate_arch_diagram.py` — paper architecture diagram script
- `docs/项目原理/` — design notes

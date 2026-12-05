<div align="center">

<a href="https://danielmastick.dev"><img src="https://raw.githubusercontent.com/hy0ren/hy0ren/main/assets/hero.svg" alt="Pixel-art title screen: Daniel Mastick, software engineer, standing on Royce Hall brick under a dusk sky over the San Gabriel Mountains. UCLA CS class of 2027, previously NASA JPL and AWS." width="100%" /></a>

</div>

Hi, I'm Daniel. I study computer science at **UCLA** (class of 2027) and I like taking on projects a level above where I am: AI tools, robots, games and mobile apps. I've shipped identity and flight-systems software at **NASA JPL** and publishing tools for AWS.com at **AWS**. Right now I'm in Seoul doing computer-vision research at Yonsei. I'm looking for full-time SWE roles starting in 2027.

<div align="center">

<a href="https://danielmastick.dev/resume.pdf"><img src="https://raw.githubusercontent.com/hy0ren/hy0ren/main/assets/world-map.svg" alt="World map of where Daniel has studied and worked. 1-1 UCLA: B.S. computer science, head TA for CS 31/32 (300+ students), Sharpe Fellow, graduating 2027. 1-2 NASA JPL: software engineering intern in 2025, built an SSO intake platform saving an estimated $200K a year. 1-3 Corsair: software developer in 2026, market-intelligence dashboard saving 250+ hours a year. 1-4 AWS: SDE intern in summer 2026, shipped the Enhanced Staging Bar to 300+ AWS.com authors. 1-5 Yonsei University, Seoul: computer-vision research on smart-glasses privacy, ongoing. Click to open the résumé." width="100%" /></a>

<sub>Click the map for my résumé.</sub>

</div>

## Select a game

<sub>Each cartridge opens its repo. The quest logs underneath open with a click.</sub>

<div align="center">

<a href="https://github.com/hy0ren/helios"><img src="https://raw.githubusercontent.com/hy0ren/hy0ren/main/assets/cart-helios.svg" alt="Helios: local LLM lab and agent harness. Runs Qwen offline on a Mac Studio and dispatches coding agents." width="49%" /></a>
<a href="https://github.com/hy0ren/Riff"><img src="https://raw.githubusercontent.com/hy0ren/hy0ren/main/assets/cart-riff.svg" alt="Riff: AI music studio, winner of the 2026 UCLA Gemini Hackathon. Turns hums and lyrics into song blueprints and Lyria renders." width="49%" /></a>
<a href="https://github.com/hy0ren/Aida"><img src="https://raw.githubusercontent.com/hy0ren/hy0ren/main/assets/cart-aida.svg" alt="Aida: turns biometric health data into a booked doctor's appointment, with plain-language summaries and a voice agent." width="49%" /></a>
<a href="https://github.com/hy0ren/wisperflow"><img src="https://raw.githubusercontent.com/hy0ren/hy0ren/main/assets/cart-wisperflow.svg" alt="Wisperflow: local push-to-talk dictation. Hold a key, speak, and Whisper types into any app." width="49%" /></a>
<a href="https://github.com/hy0ren/aloud"><img src="https://raw.githubusercontent.com/hy0ren/hy0ren/main/assets/cart-aloud.svg" alt="Aloud: a browser text-to-speech reader with word-by-word highlighting." width="49%" /></a>
<a href="https://github.com/hy0ren/Flagship-Auton"><img src="https://raw.githubusercontent.com/hy0ren/hy0ren/main/assets/cart-auton.svg" alt="Flagship Auton: an autonomous combat robot that finds its opponent with a camera and drives itself." width="49%" /></a>

</div>

### Quest logs

<details>
<summary><b>☀️ Helios</b>: my own local AI lab, running on my desk</summary>

<br>

Helios is a personal AI hub for macOS, built around one Node.js "brain" that a web app, an Electron desktop app and an Ink CLI all talk to.

- **Local models, real hardware.** It serves Qwen3.8-Flash-Next (4-bit, 111 GB of weights) and Qwen3-Coder-Next offline on an M5 Ultra Mac Studio with 256 GB of memory. A llama.cpp model manager budgets memory for weights and KV cache so the models fit.
- **Answers with sources.** A RAG pipeline grounds chat in cited passages from offline Wikipedia, Stack Overflow and paper libraries (Kiwix, plus BM25 ranking over SQLite FTS5). Private notes only ever reach local models.
- **An agent harness.** It sends Claude Code, Codex and a local Qwen coder off to run tasks on demand or on a schedule. They run sandboxed as two locked-down macOS users.
- **Voice and more.** On-device speech runs on whisper.cpp and Kokoro on MLX. There are in-chat terminals, live dev-server previews, WebAuthn passkey approvals, 20+ service connectors and 160+ test suites.

`TypeScript` `Node.js` `llama.cpp` `MLX` `Electron` `GraphQL` `SQLite`
</details>

<details>
<summary><b>🎸 Riff</b>: won the 2026 UCLA Gemini Hackathon</summary>

<br>

Riff is an AI music studio for composers and student musicians. You give it a hum, a riff, some lyrics or a Spotify playlist, and it turns that into a **Blueprint**: a JSON definition of the song's sections, chords and BPM. From there it renders full audio with Lyria, and Gemini acts as a co-writer.

- **Multimodal ingestion:** Gemini pulls the melodic contour, BPM and rhythmic feel out of hummed audio.
- **Learn Packs:** every song comes with a practice guide (chord cues, section breakdowns), plus audio, vocal-stem and MIDI export.

`React 19` `TypeScript` `Zustand` `Firebase` `Gemini` `Lyria` `Spotify API`
</details>

<details>
<summary><b>🩺 Aida</b>: from a smartwatch reading to a booked appointment</summary>

<br>

Aida (Appointment Intelligence and Data Agent) is a mobile app for people who have a hard time getting care, such as immigrants, people who aren't fluent in English, and parents managing a child's chronic condition. You upload health and insurance data, and Aida writes a plain-language summary in your language. Once you approve the summary, a voice agent finds a provider who takes your insurance and books the appointment. The provider then sees the approved intake summary.

`Expo` `React Native` `Next.js` `MongoDB Atlas` `Gemini 2.5 Flash`
</details>

<details>
<summary><b>🎙️ Wisperflow</b> + <b>🔊 Aloud</b>: speech in, speech out</summary>

<br>

Two from-scratch builds of voice tools I use every day:

- **Wisperflow** is push-to-talk dictation for the whole desktop. You hold a hotkey and talk. Whisper re-transcribes every ~1.5 s and types at your cursor, backspacing and retyping when its guess changes. It removes filler words, and you can say "scratch that" or "new paragraph". Audio never leaves your machine.
- **Aloud** is a listening library that runs entirely in the browser. It highlights each word as it's spoken, lets you click any sentence to jump there, reads at 0.5 to 3×, and parses PDFs client-side. There's no server and no account.

`Python` `faster-whisper` `JavaScript` `Web Speech API` `pdf.js`
</details>

<details>
<summary><b>🧠 More builds</b>: Cortex, Aria, Capsule, the robot</summary>

<br>

- [**Cortex**](https://github.com/hy0ren/cortex): a documentation copilot for neuropsychologists. A five-agent Claude pipeline turns a recorded visit and test scores into a structured clinical report. Built with Next.js, Deepgram Medical, Redis vector memory, and Arize for agent evals.
- [**Aria**](https://github.com/hy0ren/cf_ai_voice_assistant): a real-time voice assistant built entirely on Cloudflare. Workers AI runs Llama 3.3 and Whisper, Workflows chain speech to model to storage, and Durable Objects keep conversation memory in SQLite.
- [**Capsule**](https://github.com/hy0ren/Capsule): letters to your future self, sealed until a date you choose. It uses React 19, Express 5, MongoDB and JWT auth. [Try it](https://capsule-mocha.vercel.app).
- [**Flagship Auton**](https://github.com/hy0ren/Flagship-Auton): autonomy for a horizontal-spinner combat robot. OpenCV finds the opponent, and the bot steers itself toward it, with a manual override.
- Also: a physics engine written from scratch, and an XSS sanitizer I built in a security lab.
</details>

<div align="center">

<br>

<img src="https://raw.githubusercontent.com/hy0ren/hy0ren/main/assets/inventory.svg" alt="Inventory of tools Daniel builds with, out of 99: TypeScript 92, Python 90, React 88, Node.js 86, Java 82, LLM agents 90, Swift 76, PostgreSQL 80, Django 78, Kotlin 70, CUDA 68, OpenCV 74." width="100%" />

<img src="https://raw.githubusercontent.com/hy0ren/hy0ren/output/status-window.svg" alt="Player stats: level, lifetime GitHub contributions, commits, code shipped and public repos, refreshed nightly, plus real-world numbers: 300+ students taught, 300+ AWS.com authors, 799+ tests written, 1 hackathon win." width="100%" />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/hy0ren/hy0ren/output/github-contribution-grid-snake-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/hy0ren/hy0ren/output/github-contribution-grid-snake.svg" />
  <img alt="A snake eating this year's contribution graph" src="https://raw.githubusercontent.com/hy0ren/hy0ren/output/github-contribution-grid-snake-dark.svg" />
</picture>

### Continue?

<a href="mailto:djmastick@gmail.com"><img src="https://raw.githubusercontent.com/hy0ren/hy0ren/main/assets/btn-email.svg" alt="Email" width="31%" /></a>
<a href="https://danielmastick.dev"><img src="https://raw.githubusercontent.com/hy0ren/hy0ren/main/assets/btn-site.svg" alt="Website" width="31%" /></a>
<a href="https://linkedin.com/in/daniel-mastick"><img src="https://raw.githubusercontent.com/hy0ren/hy0ren/main/assets/btn-linkedin.svg" alt="LinkedIn" width="31%" /></a>

</div>

<!--
  Hi, source reader.
  Everything you see up there is drawn by scripts/build_art.py: no stock art, no fonts, no services.
  The room runs on a 90-second day if you leave the tab open. The train is on time.
-->

<a href="https://ved.snowbros.me">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/room-night.svg" />
    <img src="./assets/room-day.svg" width="100%" alt="Illustration of Ved's room: a beige CRT on a wooden desk reads VED.EXE, a cat sleeps on the windowsill, and a countryside train passes outside. Over about a minute and a half the afternoon turns to golden hour and then to night." />
  </picture>
</a>

<p align="center"><sub><b>VED.EXE</b> &nbsp;·&nbsp; v26.12, the summer build &nbsp;·&nbsp; shipped in December, as is tradition</sub></p>

<br/>

<img src="./assets/sky-morning.svg" width="100%" alt="" />

### 07:40 &nbsp;Good morning

Hey, I'm **Ved Chauhan**. I study Computer Engineering at Ganpat University, live in Patan, Gujarat, and run **[SNOWBROS](https://snowbros.me)**, a small independent software studio.

I like building the whole thing: the database rule that won't let a balance go wrong, the Rust binary that reads an entire codebase before you've finished blinking, and the easing curve on the button you press afterwards. I care about both ends equally, which is roughly why my projects take longer than planned and end up with more commits than anyone expected.

Outside the editor: old digital cameras, CRT monitors, trains that run past paddy fields, and problems that keep me up a little later than they should.

**I build** developer tools, native desktop apps, research software and full-stack products.<br/>
**I care about** correctness you can prove, speed you can feel and interfaces with no rough edges.<br/>
**I'm open to** engineering roles, freelance and product work, open source and research collaborations.

<br/>

<img src="./assets/sky-afternoon.svg" width="100%" alt="" />

### 13:20 &nbsp;Things I've built

Six projects, each one real and running, with source you can read. Each one taught me something the hard way.

<br/>

<a href="https://amr-drug-repurposing.yaploft.tech"><img src="./assets/print-amr.svg" width="100%" alt="Photo print of the AMR Drug Repurposing website: 'Old medicines, new questions.' 1,761 approved medicines checked." /></a>

#### AMR Drug Repurposing

**Could a medicine that's already approved for something else work against a drug-resistant superbug?** This research prototype screens 1,761 FDA-approved medicines against four resistant bacteria (MRSA, *E. coli*, *K. pneumoniae* and *M. tuberculosis*). It uses machine-learning models and molecular docking, then publishes every result on a website that shows the evidence behind each number.

- **Why:** repurposing skips years of safety work, because approved drugs already have a known human safety profile. I built it with pharmacy researchers **Kush Patel** and **Aryan Modi** (S. K. Patel College, Ganpat University). They presented it at Research Conclave 2026 and won **second prize**.
- **My part:** technical lead and principal engineer: data pipeline, labelling, models, docking and the website.
- **The interesting bits:** censored lab values are honoured (`MIC > 128 µg/mL` can only ever mean *inactive*). Ambiguous measurements are left out, not forced into a class. Every dataset version is content-addressed, and the site says plainly that model scores are not calibrated probabilities.
- **Built with:** Python, RDKit, scikit-learn, AutoDock Vina, PostgreSQL / Supabase, Next.js.
- **Status:** a working research prototype. Every prediction is a hypothesis for lab validation, never evidence that a drug works.

[**Open the live site**](https://amr-drug-repurposing.yaploft.tech) &nbsp;·&nbsp; [Case study](https://ved.snowbros.me/work/amr-drug-repurposing) &nbsp;·&nbsp; [Source](https://github.com/amrdrugrepurposing/amr-drug-repurposing-1)

<br/>

<a href="https://github.com/snowbros-labs/atlas"><img src="./assets/print-atlas.svg" width="100%" alt="Photo print of a Snowbros Atlas HTML report showing health scores and findings, next to a folded paper map." /></a>

#### Snowbros Atlas

**A Rust static analyzer for the bugs that live *between* files.** Linters look at one file at a time. Atlas maps the whole project (imports, exports, environment variables and Next.js server/client boundaries) and reports only what it can prove: circular imports, dead files, server-only code leaking into client components, unused dependencies and hardcoded secrets.

- **The rule I built it around:** same code in, same findings out. A warm-cache run is byte-for-byte identical to a cold one. Anything the resolver can't prove is reported as *unresolved*, never guessed. Every finding carries the evidence chain behind it.
- **Fast enough to forget about:** axios (431 files) in about 230 ms cold and 76 ms warm. JavaScript, TypeScript and Python all compile into one shared semantic IR.
- **Ships as:** [npm](https://www.npmjs.com/package/@snowbros/atlas), [crates.io](https://crates.io/crates/snowbros-atlas), a [Homebrew tap](https://github.com/snowbros-labs/homebrew-tap) and a [VS Code extension](https://marketplace.visualstudio.com/items?itemName=snowbros.snowbros-atlas), plus an LSP server and SARIF output for CI.
- **Built with:** Rust, tree-sitter, LSP, SARIF. Current release: v0.4.0.

```sh
npx snowbros analyze
```

[**Source & docs**](https://github.com/snowbros-labs/atlas) &nbsp;·&nbsp; [On SNOWBROS](https://snowbros.me/#case-atlas) &nbsp;·&nbsp; [Case study](https://ved.snowbros.me/work/snowbros-atlas) &nbsp;·&nbsp; [Real-world examples](https://github.com/snowbros-labs/atlas/blob/master/docs/EXAMPLES.md)

<br/>

<img src="./assets/print-trio.svg" width="100%" alt="Three pinned prints: the NOVA media player website with a burned CD, the SwiftDrop website with a paper plane, and an engraved ledger counterfoil stamped PAID for Accounic." />

#### Skill Deck

**Every Claude Code skill you have, behind one shortcut.** Press `Ctrl+Shift+K`, describe the work, and it ranks your skills and shows which words matched. Apply, and the session you are in gets them at its next step, with no restart. It also draws your codebase as a 3D map that Claude can ask for paths and line numbers. Native Rust, everything stays on the PC, MIT licensed, and looking for contributors. Windows only for now. &nbsp;[Site](https://skilldeck.snowbros.me) · [Case study](https://ved.snowbros.me/work/skill-deck) · [Source](https://github.com/VED2107/skill-deck)

#### NOVA

**A calm, honest media player.** It's a Tauri 2 shell with a React UI floating over native libmpv video, plus Rust crates for the play queue, SQLite resume and full-text library search. The UI shows only what the engine has confirmed, never what it hopes happened. Seeking is frame-accurate, and there's no account and no telemetry.
Windows 0.3.0 is out, with an experimental Android preview. The repo is honest that it isn't ready for everyone yet. &nbsp;[Site](https://nova.snowbros.me) · [Case study](https://ved.snowbros.me/work/nova) · [Source](https://github.com/VED2107/nova)

#### SwiftDrop

**Phone to PC over your own Wi-Fi: no cable, no cloud, no account.** iPhones need no app at all: scan the QR code, tap *Allow* on the PC, and files stream over parallel HTTP chunks straight to disk. Files going the other way stream from disk too, with nothing copied. There are native Flutter apps for Windows and Android, and a separate phone-to-phone path over WebRTC. Currently v1.1.0. &nbsp;[Site](https://swiftdrop.snowbros.me) · [Case study](https://ved.snowbros.me/work/swiftdrop) · [Source](https://github.com/VED2107/swiftdrop)

#### Accounic

**A personal ledger where the database, not the app, owns every balance.** It has three clients: Next.js in the browser and Flutter on Android and Windows, all on one PostgreSQL / Supabase schema. That schema handles FIFO settlement, keeps each entry in the currency it was entered in, and enforces row-level security. CI runs every migration against a throwaway Postgres. The app design is called *Counterfoil & Seal*: settlements land with a rubber stamp. &nbsp;[Latest release](https://github.com/VED2107/accounic/releases/latest) · [Case study](https://ved.snowbros.me/work/accounic) · [Source](https://github.com/VED2107/accounic)

<br/>

<img src="./assets/sky-golden.svg" width="100%" alt="" />

### 17:50 &nbsp;Side quests

Smaller things, client work and experiments. Some are finished, some are still teaching me things.

<details>
<summary><b>Open the drawer</b></summary>
<br/>

| | |
|:--|:--|
| **[Creative Engineering](https://github.com/snowbros-labs/creative-engineering)** | The SNOWBROS toolkit for motion, scroll choreography and interactive 3D, written as an AI skill plus modular TypeScript. |
| **[Mentor](https://github.com/snowbros-labs/mentor-skill)** | A Claude Code skill that either teaches you a topic from first principles or builds with you like a staff engineer. |
| **[STC](https://github.com/VED2107/STC)** | An education platform for CBSE and GSEB students: courses, mentorship and exam prep. [Live](https://stc.vercel.app) |
| **[Lunora Studio](https://github.com/VED2107/lunora-studio)** | A handmade-bouquet shop with GSAP storytelling. *Flowers fade. Memories don't.* |
| **[Vinny's Vogue](https://github.com/VED2107/vinnys-vogue)** | A fashion storefront with order operations, built on Next.js and PostgreSQL. |
| **Vinny's Atelier** | The till and back office a fashion boutique runs on every day. Private client work: the code stays private, the [case study](https://ved.snowbros.me/work/vinnys-atelier) doesn't. |
| **[CNS Notes](https://cns-notes.vercel.app)** | Exam notes for Cryptography and Network Security, arranged by syllabus, and they work offline. |
| **[VED.EXE](https://ved.snowbros.me)** | My portfolio, now a quiet editorial site. [Source](https://github.com/VED2107/portfolio) |

</details>

<br/>

<img src="./assets/sky-evening.svg" width="100%" alt="" />

### 20:30 &nbsp;What I actually work with

The stack follows the problem. Here's what I reach for and where you can see it.

| When I'm building… | I reach for | See it in |
|:--|:--|:--|
| Product interfaces | TypeScript, React, Next.js, Tailwind, GSAP | AMR site, VED.EXE, Lunora, Accounic web |
| Systems & native apps | Rust, Tauri 2, libmpv, tree-sitter, LSP | Atlas, Skill Deck, NOVA |
| Cross-platform & mobile | Flutter / Dart, Expo, some Kotlin for Android TV | Accounic, SwiftDrop, NOVA mobile |
| Data & backends | PostgreSQL, Supabase, row-level security, SQL tests, Node.js | Accounic, AMR, SwiftDrop |
| Research & ML | Python, RDKit, scikit-learn, AutoDock Vina | AMR Drug Repurposing |
| Shipping | GitHub Actions, Docker, SARIF, tagged releases with in-app updates | Atlas, Accounic, AMR |

**A few habits:** I'd rather report *unknown* than guess. I put the rule where it can be enforced: in the database, the type or the test. And I don't call something done until I've watched it work.

**Currently:** finishing the evidence explorer in AMR, getting NOVA ready for people who aren't me, and teaching Atlas more about Python.

<br/>

<img src="./assets/sky-night.svg" width="100%" alt="" />

### 23:50 &nbsp;Before you go

If you're hiring, building something, stuck on a hard problem, or just want to talk about cameras, trains or compilers, my inbox is open.

<p>
<a href="mailto:vedchauhan2107@gmail.com"><b>vedchauhan2107@gmail.com</b></a> &nbsp;·&nbsp;
<a href="https://www.linkedin.com/in/ved-chauhan2107/">LinkedIn</a> &nbsp;·&nbsp;
<a href="https://ved.snowbros.me">Portfolio</a> &nbsp;·&nbsp;
<a href="https://snowbros.me">SNOWBROS</a> &nbsp;·&nbsp;
<a href="https://github.com/snowbros-labs">SNOWBROS on GitHub</a>
</p>

<img src="./assets/room-late.svg" width="100%" alt="The same room after midnight: the lamp is off, the train has gone, the monitor says GOOD NIGHT and the cat is still asleep on the windowsill." />

The last train's gone, the cat hasn't moved since four, and the monitor has finally said goodnight. Thanks for staying a while. Leave the door open on your way out.

<sub>Every illustration here is drawn in code by <a href="./scripts/build_art.py">scripts/build_art.py</a>. Screenshots are of the real products. How it's made: <a href="./docs/PROFILE-DESIGN.md">docs/PROFILE-DESIGN.md</a>.</sub>

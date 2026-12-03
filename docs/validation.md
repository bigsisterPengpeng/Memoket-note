# Validation notes

## Current release — December 3, 2026 / 0.1.11

| Check | Result |
|---|---|
| Backend pytest | 474 passed |
| Frontend Vitest | 65 files, 380 passed |
| Shared frontend/backend contracts | 61 passed |
| Types, lint, Python static checks and desktop test | Passed |
| Publication and English-source audits | Passed |
| macOS arm64 installer | Signature, disk image, isolated backend/CLI and exact bundled-web checks passed |

Split-pane edits now enter local recovery storage immediately, before the
800 ms autosave delay. Reopening restores a newer differing title/body and queues
it for saving. A successful request clears only the corresponding local
snapshot; retained newer edits stay newer than that request's server revision.
An explicit later rename takes precedence over a recovered title. Confirmed
missing notes become read-only with a copy-before-close message. Probe mode
leaves normal recovery storage untouched.

Seven cases failed against 0.1.10. Independent review reproduced five additional
failure modes: delayed server timestamps, StrictMode cleanup writes, a probe
opened over an existing draft, continued editing after 404 and a renamed
recovered draft. All five received failing regressions before fixes. The final
suite adds 14 integration cases, including empty title/body, stale-draft rejection
and successful cleanup. The real App and API adapters run against a controlled
fictional server; the test editor simplifies CodeMirror rendering.

The production CodeMirror editor was checked with disposable Maple, Cedar and
Birch notes. A rejected split save survived page reload with the full body
restored. Retrying with Enter persisted that body, verified through the backend
and by reopening the pane. After deleting only the disposable Cedar note, its
next save returned 404: the pane retained its visible text, became non-editable
and could be closed. Both failure messages fit the 900 × 600 window without
horizontal page overflow. Owned browser viewport overrides and tabs were reset
and closed.

The installer was checked from a read-only mounted disk image. Its frozen
backend passed saved-note ZIP export, vault conflict/overwrite, attachment repair,
legacy/destination receipts, external-edit preservation and bundled-CLI checks.
Every bundled web file matches the production build. The macOS arm64 package
uses local ad-hoc signing and has no notarization. Windows/Linux installers,
live providers and a new Docker image were outside this validation.

Recovery belongs to the current browser or desktop profile and remains best
effort when local storage is full or unavailable. It does not restore a deleted
note to the library or provide synchronization between devices. Unexpected
unmounts cancel queued timers; normal in-app close/replacement still awaits
flush. No OS-level crash or native window-quit test is claimed.

Backend tests retain five third-party deprecation warnings. The frontend retains
its existing large-chunk build warning.

## Container deployment update: October 22, 2026

The Compose image was built and exercised as Linux arm64 on a macOS Apple
Silicon Docker host. Backend pytest passed all 430 cases, including a regression
test proving readiness does not probe model providers. Python static checks,
publication and English-source audits, Compose validation and Dockerfile build
checks passed. The actual image build compiled the frontend production bundle.
The build retains the existing frontend large-chunk warning.

The disposable container smoke test passed all seven groups: non-root/read-only
runtime and loopback networking; readiness and built web assets with unavailable
providers; same-origin note creation and cross-site rejection; built-in skills
and empty KITE initialization; Markdown export, NOTE CLI and MCP handshake/tool calls; consistent
stopped-library backup; and notes plus manually seeded KITE facts and original
evidence surviving container replacement. Its temporary project and volume were
removed. The real Docker build context was exported separately and inspected:
577 input files, with no local records, environment files, libraries or databases.

A browser check of the running container confirmed editor loading, typing,
autosave and reopening a saved fictional Maple note after reload. An external
MCP client also connected through `docker exec -i`, discovered eight tools and
read that fictional note through the container's stdio server. No real model,
account connector, Apple Notes automation or screen capture was exercised for
this update. This does not establish live extraction quality, Linux x86-64 or
Windows host compatibility. The macOS installer below was not rebuilt because
this update adds container deployment and a readiness route without changing
desktop behavior.

## Previous application validation: October 21, 2026

Validated on October 21, 2026 with Python 3.11.15, Node.js 22.22.3 and macOS arm64.
The final checks reuse the isolated dependency installations from the earlier
publication preparation. The CLI reuses core dependencies; the optional stdio MCP server adds the pinned MCP 2.3.0 runtime. KITE and existing application dependency versions remain pinned.

| Check | Result |
|---|---|
| Backend pytest | 429 passed |
| Frontend Vitest | 58 files, 310 passed |
| Independent frontend/backend shared contracts | 61 passed |
| Frontend types, lint and production build | Passed |
| Desktop typecheck and packaging downloader test | Passed |
| Python static analysis | No pyflakes findings in `backend/app` |
| Publication audit | No recognizable credential, private-data-path or personal-absolute-path findings |
| Source-language audit | Literal Han characters remain confined to optional translation dictionaries |

Backend tests report five deprecation warnings in third-party dependencies. The
frontend production build retains its large-chunk warning. Dependency advisory
audits passed on October 20, 2026; those results are a dated snapshot, not a claim
that no dependency can develop a vulnerability. KITE remains pinned to an upstream
commit.

## Real workflow with fictional data

The [Maple example](../examples/maple-pilot.md) uses three independently authored
fictional Markdown notes. The actual application imports them and uses GPT-4.1
to extract 14 facts. The same identifiers remain retrievable after backend
restarts. The writing workflow then produces a draft citing 10 stored facts.

Human review removes a repeated title and corrects an unsupported timing claim.
The reviewed draft has 168 whitespace-delimited words including headings. All
10 fact identifiers resolve to stored facts and readable original evidence.
Clicking a source link and returning through the note backlink works in the UI.

The actual Markdown download matches the saved body. The separate local Obsidian
export contains that same body and all 10 source identifiers. The demonstration
does not connect to real Notion, Feishu or Apple Notes accounts.

The English video uses sampled captures of those actual interactions and live
model output, with edited timing and synthetic narration. Its captions match its
transcript. Every chapter is visually inspected and the complete video/audio
stream decodes without errors. Model output and extraction results can vary.

## CLI, MCP and inline-action validation

The NOTE stdio MCP server exposes eight tools. Both the source server and the
packaged executable complete a real MCP handshake, list their tools, list the
fictional Maple notes and recall three saved facts through the running backend.
CLI creation, JSON output and Markdown export are also checked. Automated tests
cover loopback-only client URLs, read-tool allowlisting, subprocess argument
handling, diagnostic redaction, batch-launcher rejection, user isolation and
incremental imports that preserve local edits.

The official Memoket CLI 3.0.0 public catalog advertises seven recording read
tools. The UI can locate that installed CLI. Real-account recording reads and
imports have not been validated: tests use fictional tool responses, and no
personal recordings are included in the demonstration or publication.

A separate fictional rehearsal note exercises right-click Polish and the slash
menu's Data visualization action with a real model. A broad polish invents a
causal relationship and is reverted; a focused grammar improvement is accepted.
The chart explanation is corrected against the source. Review controls remain
necessary even when automated checks pass. Selection edits now preserve boundary
whitespace. Chart generation separates tool preparation from writing and inserts
validated chart artifacts without asking the model to recopy their syntax.
Bar-chart axes include zero, including when values are negative.

The revised video is approximately 119 seconds with 33 English caption cues.
The README embeds the video through a GitHub-hosted attachment. These are edited captures;
UI interactions are automated to demonstrate the workflow and review steps.
The image-generation feature appears as a menu option; the demonstrated figure
operation is data visualization.

## Regression fixes from the live run

A non-reasoning model rejected the optional `reasoning_effort` argument. The
client now retries after an explicit rejection, including replies that omit the
parameter field. Regression tests exercise normal completions, tool calls and
both streaming paths, retain output limits, and confirm that authentication,
quota and unrelated errors are not hidden.

Imported source identifiers use longer hashes than direct note ingests. Citation
recognition now covers these identifiers in frontend rendering, backend checks,
source backlinks and export handling. Shared fictional cases keep those formats
consistent. Rapidly selecting materials also exposed overlapping tray writes;
additions now queue per note and merge with the saved materials.

## UI checks

The updated screens use fictional data and retain the existing visual tokens.
Layout and interaction checks cover:

- Welcome and Export at 1280 × 720, 900 × 600, 720 × 612, 375 × 600 and 667 × 375.
- Import at 1280 × 720, 900 × 600 and 375 × 600.
- All nine Engineering template previews at 900 × 600, 720 × 612 and 375 × 600.
- Memoket import at 900 × 600 and 720 × 615, including wrapped controls.
- The original README layout was checked at 1040 × 900 and 390 × 844. Its animated preview has since been replaced by a GitHub-hosted video attachment; the demo button leads to that video section. GitHub's Markdown renderer was checked to produce a video element with playback controls.
- The visible Export button, Markdown download and local vault export.
- Clickable imported-source citations, dated original evidence and backlinks.

No horizontal overflow was found in the checked flow, import, export or template
components. Compact windows now collapse both side panes so the writing area
remains usable. Screenshots and DOM dimensions support these checks. Native
dark-mode appearance, live Notion/Feishu round trips and Apple Notes automation
permissions remain manual validation work.

The video attachment was additionally checked with GitHub's authenticated
Markdown renderer, which produced a video element with playback controls. Its
hosted media returned HTTP 200 with a video content type. On Windows, playback
of the same MP4 in the local README preview advanced to 35 seconds without a
browser media error. Private-repository attachments require repository access.

## Packaged application

The macOS Apple Silicon installer is version 0.1.3. Deep signature verification,
disk-image verification, read-only mounting and the Applications shortcut pass.
The bundled backend starts with a disposable copy of the fictional library and
serves the current frontend. It reads all 14 facts, indexes imported and manual
citations, returns source evidence and backlinks, and exports a note to a separate
local vault. No development database is bundled.

The build uses local ad-hoc signing and is not notarized. Windows and Linux
installers were not built. The installed user's application profile is not used
for this validation.

## Publication and CI

Publication checks include tracked files and non-ignored additions. Local demo
libraries, credentials, recordings used during editing, audit inputs and build
outputs stay outside the source distribution. The only published example inputs
are fictional notes and the reviewed example draft.

Automatic GitHub Actions runs remain disabled. The unused workflow template in
`docs/ci-workflow.yml.example` is available for maintainers who choose to enable
CI later. Automated tests use stubs; the separately recorded Maple workflow uses
a real configured model. These checks are not general writing-quality benchmarks.

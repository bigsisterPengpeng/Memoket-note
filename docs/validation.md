# Validation notes

## Current release — December 30, 2026 / 0.1.16

| Check | Result |
|---|---|
| Backend pytest | 560 passed |
| Frontend Vitest | 65 files, 380 passed |
| Shared frontend/backend contracts | 61 passed |
| Types, lint, Python static checks and desktop test | Passed |
| Publication and English-source audits | Passed |
| macOS arm64 installer | Signature, read-only disk image, frozen filename/ZIP/vault/HTTP checks, CLI and bundled-web parity passed |

Library ZIP and local-vault exports now fit every generated file or directory
component within 255 UTF-8 bytes, including extensions and numbered suffixes.
An 80-emoji title previously produced a 323-byte Markdown filename. The
[Linux directory-entry notes](https://man7.org/linux/man-pages/man3/readdir.3.html#VERSIONS)
explain the common 255-byte name limit and its filesystem exceptions. The old
filename writes successfully on this macOS host: this is a portable-output
contract fix, not a reproduced macOS write failure or Linux certification.

Shortening retains complete UTF-8 code points, and collision allocation checks
the fitted result. Full original titles and saved bodies remain intact. Regular
within-budget note/directory allocation stays unchanged. Duplicate clone markers
now consistently retain `.link.txt`, including short names: `Rocket.link (2).txt`
from an earlier export becomes `Rocket (2).link.txt`. Old destination files are
not moved or deleted automatically. No dependency, service, migration or CI was
added. See [path behavior and limits](connections.md).

Six initial byte-contract regressions failed while three controls passed. An
additional ASCII truncation-dot control exposed an unnecessary trim in the first
draft; it failed before that trim was removed. The short-clone extension case
failed with the original renderer loaded in an isolated disposable runtime.
All 11 new cases and 52 targeted export/path/link/vault cases now pass. Independent
read-only review found no issues and passed those 52 cases plus two disposable
mixed-Unicode and short-clone checks.

The final mounted installer exported a 16-note/two-clone fictional long-title
library. Every actual ZIP path component fits the byte bound (maximum 255), all
note IDs/full titles survive extraction, and clone extensions, numbered names,
links and attachment bytes match. A real loopback HTTP request to a generated
long link returns the correct target ID. Local-vault output, repeat export and
external-edit protection pass. Separate existing 16-note collision and 13-note
URL scenarios, all 23 unchanged retrieval comparison cases and bundled CLI also
pass. Full exporter module bytecode/constants and ZIP-builder code match final
source; bundled web hashes match the production build.

The frontend single-note download uses a separate unchanged filename path.
Total-path limits, Windows reserved/trailing-character rules and destination
normalization remain outside this component contract. Docker was unavailable;
no Linux/Windows filesystem, live destination client, provider/account, new UI
sweep or new Docker image validation is claimed. The macOS arm64 installer is
locally ad-hoc signed, without notarization. Final installer/checksum and private
evidence are retained; packaging intermediates are disposable. Existing
third-party deprecation and frontend chunk-size warnings remain.

## Previous release — December 26, 2026 / 0.1.15

| Check | Result |
|---|---|
| Backend pytest | 549 passed |
| Frontend Vitest | 65 files, 380 passed |
| Shared frontend/backend contracts | 61 passed |
| Types, lint, Python static checks and desktop test | Passed |
| Publication and English-source audits | Passed |
| macOS arm64 installer | Signature, read-only disk image, frozen API, URL requests, CLI and exact bundled-web checks passed |

Generated internal links in Markdown ZIP and local vault exports now encode
filesystem names as URL paths. A `#` in a title stays in the filename instead
of becoming a fragment; literal percent sequences such as `%2F` survive one
URL decode. Spaces, brackets, parentheses, Unicode, nested directories and
allocated collision suffixes resolve to the original exported files. Saved
content, file names, metadata, clone markers and existing external/local links
are preserved. No dependency, service, migration or CI was added.

Seven initial cases failed while three controls passed. A further two-level
folder case also failed against the old interpolation. All 11 new cases pass,
including actual ZIP extraction and local-vault API writes. An independent
read-only review passed 41 targeted export/vault cases, with no functional
findings; its release-documentation correction is included here.

The final disk image was mounted read-only. A disposable 13-note library
produced nine generated links, each requested from its exported source URL
through a real loopback HTTP file server. Every response returned the intended
note ID, including literal percent sequences, fragment characters, Unicode,
nested paths and duplicate-name suffixes. ZIP and vault bodies matched and the
stored original remained unchanged. The 16-note/one-clone collision suite,
attachment/receipt/external-edit protections, bundled CLI and all 23 unchanged
retrieval comparison cases also passed. Embedded note-body/renderer/ZIP-builder
bytecode matches final source, and bundled web hashes match the production build.

This is local file/HTTP URL validation; live Obsidian, Notion and Feishu clients
were not exercised. Windows reserved filenames and component byte-length limits
were separate portability work at 0.1.15. The component budget is addressed by
0.1.16 above; other destination constraints remain separate. No UI/layout changed and no new visual sweep,
live provider/account, Windows/Linux installer or Docker image check is claimed.
The macOS arm64 installer is locally ad-hoc signed, without notarization.
The final installer/checksum and private evidence are retained; packaging
intermediates are disposable. Existing third-party deprecation and frontend
chunk-size warnings remain.

## Previous release — December 18, 2026 / 0.1.14

| Check | Result |
|---|---|
| Backend pytest | 538 passed |
| Frontend Vitest | 65 files, 380 passed |
| Shared frontend/backend contracts | 61 passed |
| Types, lint, Python static checks and desktop test | Passed |
| Publication and English-source audits | Passed |
| macOS arm64 installer | Signature, disk image, frozen ZIP/vault API, CLI and exact bundled-web checks passed |

Markdown ZIP and local vault exports now allocate files and folders in one
collision namespace. Same-name parent notes keep independent subtrees. Case,
canonical Unicode and sanitized-name collisions receive numbered suffixes, and
root metadata/asset namespaces cannot be occupied by user folders. Original
note titles and content remain unchanged. Links and clone targets use the final
allocated paths. No dependencies, services, migrations or CI were added.

Nine initial cases failed on the previous renderer while two controls passed.
The 12 new cases cover real ZIP extraction, both file/directory traversal orders,
case/Unicode/sanitized names, existing numbered suffixes, reserved paths,
selected export links, clones, and a real local-vault API round trip. An
independent read-only review found no issues in the delta and separately passed
all 30 targeted export/vault cases. Filename byte-length, Windows device-name
and `#`/`%` URL-escaping edge cases were outside that collision fix. URL escaping
is addressed by 0.1.15 above; filesystem portability remains separate work.

The final installer was mounted read-only and exercised with 16 fictional notes
and one clone. Every note ID survived actual ZIP extraction; rewritten links,
clone targets and attachment bytes matched. Local-vault export, receipts,
repeat export and preservation of external edits passed, along with existing
conflict, attachment-repair, legacy-receipt and bundled CLI checks. All 23
unchanged retrieval comparison cases retain API parity and original-source
preservation. Embedded renderer/ZIP-builder bytecode matches the final source,
and bundled web hashes match the production build.

Corrected filenames may differ from older exports. No old destination files are
automatically moved or deleted; see [path behavior and limits](connections.md).
No application UI or layout changed. This iteration uses actual packaged-backend
deployment checks rather than claiming a new visual sweep, live provider/account,
Windows/Linux installer or Docker image verification. The macOS arm64 installer
is locally ad-hoc signed, without notarization. Packaging intermediates are
disposable; the final installer, checksum and private validation records are
retained. Existing third-party deprecation and frontend chunk-size warnings
remain.

## Previous release — December 14, 2026 / 0.1.13

| Check | Result |
|---|---|
| Backend pytest | 526 passed |
| Frontend Vitest | 65 files, 380 passed |
| Shared frontend/backend contracts | 61 passed |
| Types, lint, Python static checks and desktop test | Passed |
| Publication and English-source audits | Passed |
| macOS arm64 installer | Signature, disk image, frozen API parity, CLI and exact bundled-web checks passed |

Canonical literal regexes now reuse the existing candidate index. Recognition
requires exact reproduction by the canonical emitter; other regexes keep the
original path. Conservative folded candidate keys admit a superset, while the
final regex checks original source bytes. Source scope, query/result caps,
original evidence and persistent formats are unchanged. No dependencies,
services or CI were added.

Twelve initial regressions failed on 0.1.12 while five arbitrary-regex controls
passed. Independent read-only review reproduced an important boundary problem
in the initial NFC-based candidate keys. Twelve additional fact/line cases
failed before switching to decomposed, mark-stripped candidate keys. The final
29 new tests include canonical forms, match-boundary marks, I variants and
Hangul prefixes. A separate generated probe checked 36,786 actual regex matches
across 2,628 literals and 18,396 source variants without missing a candidate;
this is not an exhaustive Unicode proof.

The fixed 23-case benchmark preserves every returned ID and order at 1,015 and
10,015 facts. At 10,015 facts, evaluation-group warm p95 falls from 3.182 to
0.095 ms and negative-query p95 from 10.494 to 1.130 ms. Cold index construction
is reported separately. The 40-case source-scope regression also retains full
hit/source compliance. See [reproduction and limits](retrieval-evaluation.md).

The final installer was exercised from a read-only mounted disk image, using a
disposable 10,015-fact library. All 23 comparison cases match the development
backend; composed/decomposed source queries and raw-codebook preservation pass.
Existing ZIP/vault/attachment/receipt/external-edit and bundled CLI smoke checks
also pass. Bundled web hashes match the production build. No application UI or
layout changed, and this iteration uses real packaged-backend deployment checks
rather than claiming a new visual sweep.

The macOS arm64 package is locally ad-hoc signed, without notarization. No live
provider/account, Windows/Linux installer or new Docker image was verified.
Generated benchmark data and packaging intermediates are disposable; final
installer/checksum and private validation records are retained.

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

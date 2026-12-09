# StudioFree MoCap — current checkpoint and Public 1.0 roadmap

Updated **2026-11-29**. The shared installer, Azure Artifact Signing integration,
compiled engine, and production licensing implementation are in place. The
owner confirmed installation and maintenance-level uninstall on a separate
Windows laptop. Final interactive owner QA is temporarily deferred. Commercial
distribution awaits final customer terms and territories, production Gumroad
inputs, and verification of a signed production candidate. The owner accepted
the libquadmath relink verification and conditionally authorized redistribution
of all five pinned groups. Release requires final owner QA and a
completed, owner-approved demonstration video. [Commercial readiness checklist](studiofree_commercial_readiness.md)

## Production candidate preparation

- **External:** North Carolina business name confirmation, AVC and VCL responses,
  HEVC Advance agreement terms and VP8 enrollment confirmation are pending.
- **Owner:** Confirm the legal seller, privacy and regulatory obligations,
  paid professional-use coverage and lawful territories. Finalize downstream
  conditions, five-group inventory authorization, approval of the four customer
  documents, and production Gumroad setup and seat terms.
- **Codex:** Once authorized, reconcile `AppPublisher=Arcomade` with the
  approved publisher identity, synchronize the release versions, pin the
  approved docs and component spec, and generate and verify the signed candidate.
- **Project manager and owner:** The project manager plans interactive QA.
  The owner accepts the exact signed candidate and explicitly approves the
  completed demonstration video before publication.

[Build procedure and input status](studiofree_production_candidate.md) ·
[Automated candidate verification](studiofree_production_qa.md) ·
[Provisional 1.0 release notes](studiofree_release_notes_1_0.md)

**StudioFree MoCap** is the tentative public name. **MoCap** is the user-facing
shorthand. Product name and trademark review remain owner decisions. Internal
`VTA` and `vta` identifiers remain in the implementation.

## Product and architecture

The goal is human-guided recovery of usable, editable skeletal animation from
difficult single-camera real-world footage, especially multi-person, occlusion
and grappling cases. Minimize correction effort rather than optimize only for
maximum autonomous monocular mocap. Facial animation remains outside 1.0.
Generalized retargeting is not the product moat; current supported profiles and
export/retarget workflow are sufficient for the present direction.

**Architecture Cleanup M1–M5 is complete and locally deployed.** The GPL Blender
host and proprietary engine remain separate across a neutral/versioned IPC
boundary. Host-independent domain/tracking/business logic and authoritative
review/tracking/generation decisions stay in the engine. The public UI imports
no private implementation; non-authoritative UI/presentation state may remain
Blender-side. Native output application, manual Depth and target rig integration
remain public. One-shot authoritative control requests, durable jobs, neutral
file-backed provider results and private acceptance remain accepted. Provider
models may stay resident within a job. No persistent authoritative daemon is
planned for 1.0. M5 runtime/package layout remains the accepted foundation;
final installer/distribution readiness is not implied.

Current compatibility: protocol **8**, package layout **1**, ProjectState **0.9**,
development build **1.0.0-dev.m5**. See [engine ownership](vta_engine_boundary.md)
and [runtime/setup foundation](vta_runtime_installation.md).

### Approved Blender compatibility policy

- List the officially supported series (currently Blender 5.2.x and 5.3.x)
  and the builds actually tested (5.2.0 and 5.3.0 in release-extension checks).
  Label experimental and otherwise permitted versions separately.
- Permit future Blender versions by default with a nonblocking compatibility
  notice. Prefer testing for capabilities over maintaining a version whitelist
  wherever practical.
- Keep blocking known incompatible versions and installations missing essential
  capabilities. Handle absent optional capabilities by disabling or degrading
  the affected feature with a useful explanation.
- Apply the same acceptance policy during installation and at runtime. For any
  future frame provider, treat validated source-frame identity as essential and
  keep acceleration and caching optional where a safe fallback exists.

The owner approved this policy on 2026-11-29. Setup maintenance and extension
registration now share the required Blender API checks. Setup detects newer
versions and shows a nonblocking notice. Confirm the notices and scene workflow
interactively on the final candidate, including a newer permitted version.

### Video decoding feasibility

- Windows Media Foundation feasibility is complete and deferred. Both pinned
  OpenCV runtimes decoded owner CFR H.264 without FFmpeg, but tests found
  changed frame sequences, ignored rotation, and padded HEVC output. The VFR
  fixture contained 150 encoded frames. Media Foundation reported 151 and
  returned 152.
- Blender-based frame-provider feasibility is complete and deferred. Blender
  5.2.0 and 5.3.0 supplied frames to analysis, body inference, and camera
  cleanup with both OpenCV FFmpeg DLLs absent. On the VFR fixture Blender
  produced 237 timeline frames for 150 encoded frames, including 88 adjacent
  repeats. The tested transfer route required a Sequencer scratch image and
  was about 16 times slower for sequential extraction on the 597-frame clip.
- Release preparation now pins the reduced FFmpeg plugins. Both runtimes
  retain H.264 and HEVC support and can read supported video in files with
  audio tracks. The reduced plugins preserve the original VFR behavior:
  all 150 encoded frames decoded sequentially and seven sampled seeks
  returned different pixels. Frame mapping remains deferred. Verify Main10
  repeatability and real rotated phone footage during final owner QA.
  [Commercial codec assessment](studiofree_commercial_readiness.md#codec-licensing-closeout)

## Current interface and workflow

An always-visible StudioFree MoCap banner identifies the sidebar. Its workflow
sections remain in this order:

1. **MoCap Setup** — Create MoCap Workspace, Scenes (New, Load, Video Source), Camera
   and Playback, Display. Repeated Create produces distinct workspaces and assigns
   the new workspace to the invoking window. Visible interactive tab/sidebar focus
   remains subject to manual review; sidebar opening is best-effort normal RNA.
2. **Analyze** — Whole Source / Frame Range evidence analysis.
3. **Character Management** — Create New Character, Available Characters,
   Rename, Delete. Management selection is independent of assignment, generation,
   tracking, retarget and object/preview selections.
4. **Character Assignment** — assignment-target Character directly above
   Candidate; assignment/suppression marks, then Apply Marked. Assignment marks
   identify the target Character by name. Repeat is a menu/Preview-J convenience,
   not a sidebar button: it creates an ordinary pending mark and advances one
   frame; Apply Marked is still required. Occluded / Not Visible / No Valid
   Candidate remain supported; their final UI/semantic treatment remains open.
   The redundant Clear Assignment sidebar button is removed; equivalent selected
   assignment-review-key deletion and underlying command-menu paths remain.
5. **Update Tracking** — explicit bounded reconciliation when useful; it does
   not silently reconcile every pending region or edit unrelated Characters.
6. **Animation** — Coverage: Whole Source / Frame Range; Start/End appear in
   Frame Range. Selected Character rows still control Character scope. Real job
   phases/progress, cancellation, recovery and transactional output remain.
7. **Overview** — flat passive cached/readily available information; cheap to
   render, no generation-range duplication or nagging about every unresolved
   tracking region.
8. **Export / Retarget** — current evaluated native animation/export and the
   supported target-profile workflow.
9. **Resources** — Preferences, logs/support, runtime/version information, Credits.

Fixed Depth remains the default. Manual depth movement uses the viewport gizmo
and native selectable/deletable Depth keys; its redundant sidebar button is gone.
Remove Camera Movement remains rotation-only. **Restore Source Alignment** is
always visible in Animation Cleanup and disabled when unavailable. Its protected
restore reinstates saved generated Root channels, preserves later Object Mode/
limb edits and leaves the source camera unchanged. It is distinct from Restore
Last Protected Edit for destructive review edits. See [workflow](vta_ui_workflow.md).

The [bounded animation-editing compatibility pass](research/studiofree_mocap_animation_editing_20261110.md)
preserves sparse anchors during rotation cleanup, adds Cancel-default mixed-range
regeneration choices per Character, and exposes native Scene markers plus basic
Blender-like selection in the MoCap timeline. Automated validation is complete;
foreground editing/visual acceptance remains pending. No automatic stabilization
or change to review/tracking authority is included.

## QA and UI development policy

Owner manual review has passed portions of assignment UI, suppression UI and
prior depth-gizmo behavior; layout/polish review is ongoing. This is **not full
post-deployment acceptance**. Clear Selected Review Keys' confirmed-dialog/busy
lifecycle regression and Update Tracking's deferred callback-registration
regression were reproduced, repaired, deployed and regression-tested. Pending
reconciliation now has visible contextual/menu recovery access. Do not infer
whole-build acceptance from individual fixes or automated totals.

UI Pass 4 recorded 906 full public tests plus later focused checks. UI Pass 5
recorded 107 focused source checks and 17 installed checks, with no full-suite
rerun. Those counts describe their respective checkpoints and overlap; they are
not a new combined current-build full-suite claim. Earlier coordinated deployment
recorded 873 public / 537 private checks. Current QA.blend and QA_vta remain the
owner-authored regression fixture; [preservation rules](qa_workflow.md) apply.

**There is no required pre-release “UI freeze.”** UI refinement may continue up
to release. Avoid unnecessary structural churn; validate proportionally to risk;
preserve domain semantics and architecture. Major release/package work should
not casually destabilize the UI. Mostly visual/layout passes should use focused
UI/registration/regression tests. Run broad suites when changes touch shared
lifecycle, authority, persistence, architecture or other broad behavior, rather
than automatically for each layout edit.

## Engineering evidence and remaining Public 1.0 work

| Area | Current evidence | Remaining gate |
| --- | --- | --- |
| Architecture, UI and licensing | M1–M5, the compiled private engine and worker modes, Gumroad activation and seat policy, DPAPI cache, and Blender licensing feedback are implemented. Live disposable-product responses and focused policy tests are recorded. | Production Gumroad ID and settings, live activation on the signed candidate, and owner acceptance of the interactive workflow. |
| Portable AI runtime | Separate pinned CPython 3.12 control/body/analysis environments passed relocated import and representative GPU inference checks. | Clean-machine GPU/driver compatibility and final package verification. |
| Offline installer and maintenance | The owner confirmed installation and maintenance-level uninstall. The shared installer now displays native uninstall confirmation before verification and keeps progress visible through cleanup. The QA ZIP includes early Blender discovery and staged setup progress. The laptop recorded 20 min 13 sec for maintenance. [Installer lifecycle](studiofree_installer_lifecycle.md) | Final interactive install and uninstall checks with the updated package, including visible feedback, setup timings, and owner-data preservation. |
| Blender support and Scenes | 5.2.x and 5.3.x are officially supported. 5.0.x and 5.1.x are experimental with a setup notice. Headless release-extension tests covered installation, panel setup, runtime discovery, scene creation and keyframe save/reopen. 4.5 LTS is unsupported because it lacks the workspace Sequencer API. The revised Scenes controls are in the signed QA ZIP. Delete Scene is deferred because native deletion can break surviving scene references and existing recovery can prune companion records. [Owner QA handoff](research/studiofree_owner_laptop_qa_final_20261127.md) | Interactive StudioFree runtime, licensing UI, tooltip, source selection, and real-clip animation on the laptop. |
| Distribution compliance | Exact Microsoft and Intel matches, the Community redistribution basis, Meta acquisition evidence and owner attestation, readable adapter approval and accepted nvJitLink filename uncertainty are recorded. The owner accepted the libquadmath relink and conditionally approved the five inventories, including the revised analysis and body groups. | Finalize customer terms and lawful sales territories, resolve codec coverage including paid professional use, and record final commercial inventory approval. Verify the signed package and legal bundle. [Commercial readiness checklist](studiofree_commercial_readiness.md) |
| Security and signing | Azure Artifact Signing is integrated. The shared Inno setup and uninstaller passed Public Trust, publisher and timestamp checks, and the commercial gate rejects the signed internal QA setup. [Signing runbook](studiofree_artifact_signing.md) | Build and independently verify the actual production-signed candidate using the documented version, provenance and product gates. |
| Documentation | [Provisional EULA](studiofree_eula.md), [provisional Privacy Notice](studiofree_privacy_notice.md), [customer guide](studiofree_customer_guide.md) and [support guide](studiofree_support.md) are version controlled. The official business email and policy choices are recorded. | Confirm publisher identity, resolve legal and implementation questions, approve the exact documents for the commercial version, and verify access from the ZIP and after installation. [Document approval requirements](studiofree_commercial_readiness.md#customer-documents-and-release-approval) |
| Demonstration video | Completion and owner approval are pending. | **Mandatory before release.** Complete the StudioFree MoCap demonstration video and obtain explicit owner approval of the final cut. |

The current milestone is **commercial closeout and production inputs**. When
owner QA resumes, exercise the signed internal build with a fresh disposable
clip in Blender 5.3 through source selection, analysis, Character assignment,
generation, save/reopen, and export or retarget. Then complete live production
activation and acceptance on one signed candidate built from approved inputs.
Finish the demonstration video and obtain owner approval before publication.
The [release strategy](vta_release_strategy.md) and historical reports retain
their original checkpoints. The [current closeout](studiofree_commercial_readiness.md)
tracks the release decisions and remaining work.

The [1.1 native rigging roadmap](vta_release_strategy.md#native-character-rigging-for-11)
records the owner-approved native fitting results and fidelity priorities.
The [retargeting research closeout](research/vta_retargeting_research_closeout_20261209.md)
records the experimental techniques awaiting integration decisions.

# StudioFree MoCap 1.0 candidate verification

## Automated production verification

1. Record the ZIP size and SHA-256, archive inventory, build report, and
   installer receipt. Verify the manifest and file hashes, installer-side
   authentication, and the setup and uninstaller signatures against the
   expected Public Trust subject, profile EKU, trust chain, and timestamps.
2. Verify the compiled engine identity, production product binding, authorized
   component file sets, pinned reduced codecs and models, runtime import
   closure, and representative offline inference. Confirm that private engine
   source and internal-test identity are absent. Retain focused authentication,
   licensing, Blender compatibility, and maintenance regression evidence.
3. Verify the approved customer documents, exact third-party notices and
   corresponding source, and the FFmpeg replacement and OpenBLAS relinking
   materials in the candidate. Archive results for the same ZIP presented to
   the owner.

## Owner acceptance

The project manager owns interactive QA planning. The owner must accept the
exact signed candidate, including the installed customer and legal document
links. Keep the canonical `QA.blend` and `QA_vta` out of test runs. The completed
demonstration video requires separate, explicit owner approval before release.

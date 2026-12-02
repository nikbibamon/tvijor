# Tvijor upstream source snapshot — gpt-6-luna

## Decision metadata

- author_agent: codex
- requested_model: gpt-6-luna
- served_model: gpt-6-luna
- served_model_evidence: runtime model context
- decided_at: 2026-12-02
- task_id: TVIJOR-HERDR-SNAPSHOT-20261202
- session_id: 01a238da-8829-7ca1-941a-b55f695500c5

## Source

- Upstream repository: https://github.com/herdrdev/herdr
- Pinned branch at retrieval: master
- Pinned commit: e8d7d9705a7a2c89cef4dd42079379f05685af87
- Commit tree: cebb53a1b4281a791d55f3c8e5c189358192549f
- Upstream commit time: 2026-11-19 22:15:13 UTC
- Snapshot retrieved: 2026-12-02 UTC
- Upstream license reported by GitHub: Apache-2.0
- GitHub reports the upstream commit signature as verified.

The source is imported as a pinned file snapshot under upstream/herdr/.
Its archive SHA-256 is
364730fe096f2f79749c3e7d7204951406437ecb8161b8d93b6fc42ccde9100d.

## Integrity and notices

The pinned Git object tree contains 3,587 entries: 3,113 files and 474
directories. Each imported file's Git blob SHA-1 and executable mode was
compared with the pinned tree. All paths, file contents, and modes matched.
The snapshot has no Git submodules or symbolic links.

The upstream license files remain at their original paths:

- upstream/herdr/LICENSE
- upstream/herdr/vendor/libghostty-vt/LICENSE
- upstream/herdr/vendor/libghostty-vt/pkg/afl++/LICENSE

The pinned tree has no NOTICE, COPYING, or COPYRIGHT files. No upstream
license or notice file was edited. Keep these files with any redistribution
of the imported source and review their scope before modifying or packaging
the vendored components.

The archive and verification receipts are retained outside this checkout at
/mnt/HC_Volume_107088246/aios-artifacts/tvijor-herdr-evidence-20261202/.
The receipt source-verification.json records the pinned tree comparison and
archive hash.

## Status and scope

This branch adds an upstream source snapshot beneath upstream/herdr/. It is a
separate import in Tvijor, with no native GitHub fork relationship or automatic
upstream synchronization configured. The Tvijor repository uses SHA-256 Git
objects, while this pinned upstream source uses SHA-1 objects.

The snapshot is source-only. No application integration, provider adapter,
runtime coupling, or upstream build was added or validated by this import.
GitHub workflow files remain nested under upstream/herdr/.github/workflows and
are not workflows at Tvijor's repository root.

The Tvijor CLI and its local transcript export remain independent of this
snapshot. This provenance record identifies the upstream source and license
for maintainers and redistributors.

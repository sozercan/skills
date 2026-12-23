# Capture memory

Autoreview stores source text, evidence and Git patches in a private temporary
file outside the reviewed repository. It checks file identity before and after
reading, validates UTF-8 across block boundaries and retains the exact bytes,
including line endings. The helper keeps Git paths, modes, stages, source
identities and evidence roles separate. It verifies the live inputs again
before review and publication.

Partitioning uses byte ranges in the frozen text. Each planned pass references
its change, framing and evidence. The helper checks the size of every pass
and any native transport limits before starting the first pass. It renders
one complete prompt at a time. All passes must complete for a clean result.
A required context that cannot fit still blocks review.

Temporary storage grows with input, formatted copies and pass framing.
Revalidation releases its scratch space after each check. Closing the review
also closes the private files on preparation errors, failed reviews, timeouts
and cancellation. Leave enough free space in the external temporary directory.
A storage failure stops review. There is no per-file limit for ordinary text.

Memory still depends on the selected prompt budget, path and pass counts,
allocation metadata and reviewer results. Images and gzip projections have
their own limits. Git and reviewer processes have separate memory costs.

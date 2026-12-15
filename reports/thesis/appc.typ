#import "template.typ": ph

// Appendix C - code and data availability - S7, Sat 14 Nov

= Code and Data Availability <app-code>

The code, the tests and the sources of this manuscript are in the repository at
https://github.com/3gerberas/hormuz-oil-fragmentation, under the MIT licence. The build submitted with
this thesis is the commit tagged `v1.0-complete`. The raw downloads are not committed. The name and the SHA-256 hash of every raw file
from which the results were built are recorded in `data/log/MANIFEST.csv`, so that a copy of the data can be
checked against the build byte by byte. The raw files of the download from which the results were built are also
kept in one archive outside the repository. The hash of the archive is recorded in the same file, so that the
archive can be verified in the same way. The archive is available from the author on request.

Every quantity that this thesis computes is produced by code from the raw
downloads, and none is transcribed by hand. Two kinds of value are typed in the text. The first are those published in
cited work, which carry their citation. The second are the constants of the design that the text states in words, such as
the bandwidths of the test of the shift, the length of its baselines and the largest number of breaks searched
for, which are fixed in the code. Two checks of the risk chapter, described in words in @sec-limitations, were run
outside this build, and no figure from them is quoted. @lst-rebuild gives the
procedure: the archive is unpacked into `data/raw`, `uv sync` installs the exact dependency versions recorded in
`uv.lock`, `src.run_all` regenerates every table, figure and inline scalar from
the raw files already on disk, and Typst then compiles the manuscript against
those regenerated outputs.

The rebuild deliberately requires no network access. Downloading is a separate
command, `src.ingest.download`, because the vendors' histories are revised and
re-requesting them would make a rebuild depend on the day it was run. Keeping
the two apart is what allows an identical document to be reproduced from an
archived raw snapshot years later. Each stage resolves the single most recent
download date that carries every series that stage needs, and prints
which date it chose and which fresher files it therefore ignored. No table
mixes one vendor's data from one day with another's from a different day.
Because the download command writes every series of a vintage together, the
stages in practice resolve to the same date. They still choose independently
rather than being held to a common vintage by construction, so the date each one
reports is printed when it runs and is not stored with the results. The one exception is the validation of 2022 (@sec-validation),
whose three FRED series are downloaded by a command of their own and frozen in an archive of their own. One of them, the gold index, is marked by FRED as needing approval before redistribution, and its terms were not read, so that archive is not offered for redistribution. A rebuild from the main archive alone therefore stops at that
stage until `uv run -m src.ingest.download --validation` has fetched the three series again from FRED. The
validation can then differ if FRED has revised them. A complete fresh download, in place of the archive, also
needs `uv run -m src.ingest.download --sc-contracts` for the listing of every SC contract.

Scalars quoted in the prose are read from a generated file rather than typed
into it. Because each stage writes only
its own entries, an incomplete run would leave the remaining entries unresolved,
and the affected sentences would render a placeholder in place of a number. A
full rebuild therefore ends by checking that every scalar the manuscript quotes through its number macros
has in fact been written, and reports failure if any has not. If a scalar read other than through the number macros is missing, the compilation of the manuscript stops instead. A partial
rebuild therefore cannot be mistaken for a finished one.

#figure(
  ```bash
  unzip raw-<vintage>.zip -d data/raw     # the archived download
  uv sync                                 # exact versions from uv.lock
  uv run -m src.run_all                   # every stage, offline, from data/raw
  SOURCE_DATE_EPOCH=1767200400 typst compile reports/thesis/main.typ reports/thesis/thesis.pdf
  ```,
  caption: [Rebuilding every output from the archived raw data.],
  kind: raw,
  supplement: [Listing],
) <lst-rebuild>

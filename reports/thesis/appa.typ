#import "template.typ": ph, phnote, phcite, phref, phfig, phtab, phcode, num, nums, longdate

// Appendix A - roll dates and contract identity (T2) - S7, Fri 13 Nov
// The table is generated; this file only presents it (see tables/T02_roll_dates.csv).

= Roll Dates and Contract Identity <app-roll-dates>

// The WTI jumps that Brent shares, and the WTI roll dated on the negative settlement. T02 columns: 0 series, 1 and 2
// contract year and month, 3 computed last day, 6 roll date, 8 method.
#let contract-label(year, month) = datetime(
  year: int(year),
  month: int(month),
  day: 1,
).display("[month repr:short] [year]")
#let iso-day(d) = {
  let (y, m, day) = d.split("-").map(int)
  datetime(year: y, month: m, day: day).display("[day padding:none] [month repr:long] [year]")
}
#let jumps(series) = csv("tables/T02_roll_dates.csv").slice(1).filter(r => r.at(0) == series and r.at(8) == "jump_detected")
#let shared-jumps = {
  let brent = jumps("BZ=F").map(r => r.at(6))
  let rows = jumps("CL=F").filter(r => brent.contains(r.at(6)))
  assert(rows.len() > 0 and rows.all(r => r.at(6) > r.at(3)), message: "a WTI jump shared with Brent no longer falls after the last day")
  rows.map(r => r.at(6))
}
#let negative-roll = jumps("CL=F").find(r => r.at(6) == nums.at("wti_negative_settlement"))
#assert(negative-roll.at(6) < negative-roll.at(3), message: "the negative settlement no longer precedes the last day")

@tab-roll-dates lists every contract switch behind the three front-line series.
The three series reach it by two different routes, and the Method column records
which.

For Brent and WTI the continuous futures series splice contracts without saying
when, so each switch has to be _inferred_. The contract's exchange termination
date is computed from the NYMEX and ICE rules, and the
#num("roll_search_days") trading days either side of it are searched for a
return whose modified $z$-score, which is median-based and measured against a
local baseline, reaches #num("roll_jump_z"). A month whose window holds no such move
is recorded as an assumed expiry, at the computed date itself. Of
#num("roll_contract_months_brent_wti") contract months,
#num("roll_jumps_detected_brent_wti") carry a detected jump. A detected jump is not proof of a switch, because prices
alone cannot separate a switch from a market move in the same window, and some of these dates are probably market moves.
For WTI the date given to the #contract-label(..negative-roll.slice(1, 3)) contract, #longdate("wti_negative_settlement"), is the day of the negative
settlement, which came before the contract's last day. The WTI dates #shared-jumps.map(iso-day).join(", ", last: " and ") fall
after the last day of the expiring contract, and Brent has a detected jump on the same days. Where a detected
date is a market move, the true switch lies on another day, which the table does not record. The vendor
publishes no per-contract history for these two tickers. The _size_ of each
splice therefore cannot be recovered, only its approximate date, and the two gap columns
of the table are not available for any Brent or WTI row.

For Shanghai SC the switch is _observed_ rather than inferred. The series is
constructed in this thesis from the exchange's per-contract daily listing, so
the day the front-line contract changes is known exactly. Both contracts are also quoted on the last day of the old one, which
measures the splice directly. The #num("roll_switches_sc") SC switches are
therefore reported with two distinct figures, which must not be confused. The
_roll gap_ compares the two contracts on the last day both are quoted, so it is
purely the step the splice introduces. Its median absolute value is
#num("roll_gap_abs_median_pct_sc", digits: 2) per cent, and it is positive at
#num("roll_gap_positive_sc") of #num("roll_switches_sc") switches, a lean in
one direction and not symmetric noise. The signs of successive rolls
may not be independent, however, so the sign test of @ch-data overstates the evidence. The _spliced return_ is the one-day move
the constructed series prints on the roll date, which is the gap plus that day's
genuine market move. Its median absolute value is
#num("spliced_return_abs_median_pct_sc", digits: 2) per cent. Only the first is
an artefact of changing contract, and treating the second as one overstates the
artefact and can misattribute its direction.

The switch is read off the listing rather than from INE's stated cessation rule
because that rule is contradicted by SC's early history, as
@sec-contract-mechanics sets out.
// Presentation only: every row and number of the generated table is kept.
#let series-name = ("BZ=F": "Brent", "CL=F": "WTI", "SC": "SC")
#let method-name = (
  "jump_detected": "Jump detected",
  "assumed_expiry": "Assumed expiry",
  "observed_switch": "Observed switch",
)
#let or-na(v) = if v == "" { "n/a" } else { v }

#figure(
  table(
    columns: 8,
    align: (left, left, left, left, right, left, right, right),
    table.header(
      repeat: true,
      [Series], [Contract], [Last day], [Roll date], [$|z|$], [Method],
      [Gap (%)], [Spliced return (%)],
    ),
    ..csv("tables/T02_roll_dates.csv")
      .slice(1)
      .map(r => (
        series-name.at(r.at(0)),
        contract-label(r.at(1), r.at(2)),
        r.at(3),
        r.at(6),
        r.at(7),
        method-name.at(r.at(8)),
        or-na(r.at(9)),
        or-na(r.at(10)),
      ))
      .flatten(),
    table.hline(),
  ),
  caption: [Contract switches for the three front-line series. Contract is the
    delivery month. Last day is the computed termination date for Brent and WTI
    and the contract's last observed day in the exchange listing for SC. Roll
    date is the day of the detected jump for Brent and WTI where there is one,
    and otherwise the computed termination date, which is the last day on the
    old contract. For SC it is the first session on the next contract. $|z|$ is the absolute
    modified $z$-score of the one-day return that identifies the switch: the
    largest in the search window for Brent and WTI, and the return on the roll
    date itself for SC, each measured against a median-based local baseline.
    Method is how the roll date was established: a jump was detected in the
    window, none was and the computed termination date is used (an assumed
    expiry), or the switch is observed in the SC listing. Gap compares the two contracts
    on the last day both are quoted, isolating the splice. Spliced return is
    the return the constructed series prints on the roll date, which also
    contains that day's own market move. Both are n/a for Brent and WTI, whose
    vendor publishes no per-contract history.],
) <tab-roll-dates>

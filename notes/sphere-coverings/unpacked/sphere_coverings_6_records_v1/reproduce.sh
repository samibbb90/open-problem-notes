#!/bin/sh
# reproduce.sh: re-check the 6 improved coverings of the sphere in this deposit (version 1.0).
#
# Requirements: a POSIX shell (sh), python3 3.6 or later (standard library only), ruby 2.5 or later
#   (no gems), and shasum or sha256sum. No network access is needed, and nothing is installed.
# Time: under a minute on one core of a recent laptop. Memory: well under 1 GB.
#
# Usage:  sh reproduce.sh
#   The script changes into its own folder and uses relative paths only. The full output of every
#   verifier run is written to reproduce_logs/ (replaced on each run). The printed lines should
#   match expected_output.txt; on another platform the last printed digit of an enclosure may
#   differ, but no PASS or FAIL may.
#
# Checks (one PASS or FAIL line each, then ALL PASS or FAILED):
#   integrity    every file listed in SHA256SUMS has its recorded SHA-256 hash.
#   For each of the 6 rows N, against the table value R(N) in certificates/table_values_2026-12-23.txt:
#   V1 exact     python3 -I verify/V1/verify_cover.py certificates/exact/N<N>_points_exact.txt
#                  certificates/triangles/N<N>_triangles.txt R(N)
#                PASS if it certifies R* <= R(N) - 1e-6 deg, with empty circumcaps and a certified enclosure.
#   V2 exact     ruby verify/V2/verify_cover.rb certificates/exact/N<N>_points_exact.txt N R(N)
#                  --triangles certificates/triangles/N<N>_triangles.txt
#                PASS if it certifies R* < R(N) - 1e-6 deg (exit code 0) and its own facet set equals the
#                triangle file (the triangle file is only compared, never used in V2's proof).
#   claims       python3 -I verify/compare_claims.py: the enclosures, the rounded values and the gain
#                printed by V1 and V2 agree with certificates/claimed_values.txt (the values in README.md).
#   V2 decimal40 ruby verify/V2/posted_to_exact.rb maps certificates/decimal40/cov3-N.txt exactly onto
#                the sphere; V2 then certifies R* < R(N) - 1e-6 deg for it, with the same enclosure as
#                for the exact file.
# Every job runs under nice -n 10, with a CPU-time limit of 1800 s (ulimit -t) and one thread.

cd "$(dirname "$0")" || exit 2
ulimit -t 1800 2>/dev/null || echo "# warning: could not set the CPU-time limit (ulimit -t 1800)"
OMP_NUM_THREADS=1; OPENBLAS_NUM_THREADS=1; MKL_NUM_THREADS=1; VECLIB_MAXIMUM_THREADS=1
export OMP_NUM_THREADS OPENBLAS_NUM_THREADS MKL_NUM_THREADS VECLIB_MAXIMUM_THREADS

ROWS="62 63 65 67 81 96"
TABLE=certificates/table_values_2026-12-23.txt
CLAIMED=certificates/claimed_values.txt
LOG=reproduce_logs
EXPECTED_CHECKS=25
NPASS=0
NFAIL=0
pass() { echo "PASS $*"; NPASS=$((NPASS + 1)); }
fail() { echo "FAIL $*"; NFAIL=$((NFAIL + 1)); }

for tool in python3 ruby; do
  if ! command -v "$tool" >/dev/null 2>&1; then
    echo "FAILED: $tool not found (see the requirements at the top of reproduce.sh)"
    exit 2
  fi
done
if command -v shasum >/dev/null 2>&1; then SHA="shasum -a 256"
elif command -v sha256sum >/dev/null 2>&1; then SHA="sha256sum"
else SHA=""
fi
rm -rf "$LOG"
if ! mkdir -p "$LOG"; then echo "FAILED: cannot create the folder $LOG"; exit 2; fi

echo "reproduce.sh: 6 improved coverings of the sphere by N equal caps (deposit version 1.0)"
echo "table values: $TABLE (fetched 2026-12-23T16:07:36Z)"

# 1. Integrity of the deposit.
if [ -z "$SHA" ]; then
  fail "integrity: neither shasum nor sha256sum was found"
elif $SHA -c SHA256SUMS > "$LOG/sha256_check.txt" 2>&1; then
  pass "integrity: all $(grep -c . SHA256SUMS) files listed in SHA256SUMS have the recorded SHA-256"
else
  fail "integrity: some files differ from SHA256SUMS (see $LOG/sha256_check.txt)"
fi

# 2. The 6 rows.
for N in $ROWS; do
  R=$(awk -F'|' -v n="$N" '$1 + 0 == n { print $2 }' "$TABLE" | sed 's/[^0-9.]//g')
  if [ -z "$R" ]; then
    fail "N=$N: no table value in $TABLE"
    continue
  fi
  P=certificates/exact/N${N}_points_exact.txt
  T=certificates/triangles/N${N}_triangles.txt
  D=certificates/decimal40/cov3-$N.txt
  O1=$LOG/V1_N$N.txt
  O2=$LOG/V2_N$N.txt
  O3=$LOG/V2_decimal40_N$N.txt
  X=$LOG/cov3-${N}_projected_exact.txt

  # V1 (Python, exact rational arithmetic; checks the supplied triangulation).
  nice -n 10 python3 -I verify/V1/verify_cover.py "$P" "$T" "$R" > "$O1" 2>&1
  e1=$?
  if [ $e1 -eq 0 ] && grep -q "^points=$N triangles=" "$O1" \
     && grep -q "empty_caps=yes (violations 0)" "$O1" \
     && grep -q "(certified lo:True hi:True)$" "$O1" \
     && grep -q "^VERIFY N=$N .* -> BEATS RECORD BY MARGIN$" "$O1"; then
    pass "N=$N V1 exact: R* in [$(sed -n 's/^R\* = in \[\(.*\)] deg .*/\1/p' "$O1")] deg; R* <= $R - 1e-6 deg certified"
  else
    fail "N=$N V1 exact (exit code $e1): see $O1"
  fi

  # V2 (Ruby, exact Integer/Rational arithmetic; tests every triple of points as a hull facet).
  nice -n 10 ruby verify/V2/verify_cover.rb "$P" "$N" "$R" --triangles "$T" > "$O2" 2>&1
  e2=$?
  if [ $e2 -eq 0 ] && grep -q "^points=$N exact_on_sphere=yes distinct=yes" "$O2" \
     && grep -q "^origin strictly inside hull: yes" "$O2" \
     && grep -q "^triangle list check: IDENTICAL to supplied list" "$O2" \
     && grep -q "^RUBY-VERIFY N=$N R\* in .*: R\*<R(N) CERTIFIED; R\*<R(N)-1e-6 CERTIFIED; gain_approx=.* -> BEATS$" "$O2"; then
    pass "N=$N V2 exact: R* in [$(sed -n 's/^R\* certified in \[\(.*\)] deg .*/\1/p' "$O2")] deg; R* < $R - 1e-6 deg certified"
  else
    fail "N=$N V2 exact (exit code $e2): see $O2"
  fi

  # The values stated in README.md against what V1 and V2 printed.
  nice -n 10 python3 -I verify/compare_claims.py "$N" "$CLAIMED" "$TABLE" "$O1" "$O2" > "$LOG/claims_N$N.txt" 2>&1
  e=$?
  msg=$(sed -n '1s/^PASS //; 1s/^FAIL //; 1p' "$LOG/claims_N$N.txt")
  if [ $e -eq 0 ]; then pass "$msg"; else fail "${msg:-N=$N claims: no output} (exit code $e)"; fi

  # V2 on the 40-decimal file, after its exact projection onto the sphere.
  nice -n 10 ruby verify/V2/posted_to_exact.rb "$D" > "$X" 2> "$LOG/projection_N$N.err"
  e3=$?
  nice -n 10 ruby verify/V2/verify_cover.rb "$X" "$N" "$R" --triangles "$T" > "$O3" 2>&1
  e4=$?
  enc2=$(sed -n 's/^R\* certified in \[\(.*\)] deg .*/\1/p' "$O2")
  enc3=$(sed -n 's/^R\* certified in \[\(.*\)] deg .*/\1/p' "$O3")
  if [ $e3 -eq 0 ] && [ $e4 -eq 0 ] && [ -n "$enc3" ] && [ "$enc3" = "$enc2" ] \
     && grep -q "^RUBY-VERIFY N=$N R\* in .*: R\*<R(N) CERTIFIED; R\*<R(N)-1e-6 CERTIFIED; gain_approx=.* -> BEATS$" "$O3"; then
    pass "N=$N V2 decimal40: cov3-$N.txt has the same certified enclosure; R* < $R - 1e-6 deg certified"
  else
    fail "N=$N V2 decimal40 (exit codes $e3, $e4): see $O3"
  fi
done

TOTAL=$((NPASS + NFAIL))
if [ $NFAIL -eq 0 ] && [ $NPASS -eq $EXPECTED_CHECKS ]; then
  echo "ALL PASS ($NPASS of $EXPECTED_CHECKS checks)"
  exit 0
fi
echo "FAILED ($NFAIL of $TOTAL checks failed; $EXPECTED_CHECKS checks expected)"
exit 1

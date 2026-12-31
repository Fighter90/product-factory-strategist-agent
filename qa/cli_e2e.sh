#!/usr/bin/env bash
# Сквозная проверка CLI в чистом проекте: bash qa/cli_e2e.sh ru|en. Проверяется код этой папки, а не установленный pfs. Нужна сеть (одна страница Википедии).
# run — команда обязана пройти; bad — обязана получить отказ без трейсбека. В EN любая русская строка печатается как RU-TEXT.
set -u
ROOT=$(cd "$(dirname "$0")/.." && pwd); pfs(){ PYTHONPATH=$ROOT python3 -m tools.pfs "$@"; }
W=$(mktemp -d); export PFS_PROJECTS_DIR=$W/prj
mkdir -p $PFS_PROJECTS_DIR; L=$1; F=0; N=0
run(){ N=$((N+1)); out=$(pfs "$@" 2>&1); rc=$?; if [ $rc -ne 0 ] || echo "$out" | grep -q Traceback; then F=$((F+1)); echo "FAIL rc=$rc: pfs $*"; echo "$out" | tail -3; fi; if [ $L = en ] && echo "$out" | grep -qE '[А-Яа-я]'; then echo "RU-TEXT: pfs $1 ${2:-}: $(echo "$out" | grep -E '[А-Яа-я]' | head -2 | cut -c1-160)"; fi; }
bad(){ N=$((N+1)); out=$(pfs "$@" 2>&1); rc=$?; if [ $rc -eq 0 ] || echo "$out" | grep -q Traceback; then F=$((F+1)); echo "NOT-REJECTED rc=$rc: pfs $*"; echo "$out" | tail -3; fi; }
if [ $L = en ]; then T="Pet-care retention"; Q="Our pet-care app keeps fewer paying users after month two. What should we change?"; C1="Paid users renew at 42 percent in month two"; else T="Удержание зоомагазина"; Q="В приложении зоомагазина после второго месяца остаётся меньше платящих. Что менять?"; C1="Во втором месяце продлевают 42 процента платящих"; fi
printf '%s\n' "$C1. " "$C1. " "$C1 (own export, 2026)." > $W/s_$L.txt
printf 'user,date,event\n' > $W/e_$L.csv; for u in $(seq 1 40); do echo "u$u,2026-09-$(printf %02d $((u%28+1))),visit"; [ $((u%2)) = 0 ] && echo "u$u,2026-10-$(printf %02d $((u%28+1))),signup"; [ $((u%4)) = 0 ] && echo "u$u,2026-11-$(printf %02d $((u%28+1))),pay"; done >> $W/e_$L.csv
run new --lang $L "$T" "$Q"; run status; run next; run route "$Q"; run list; run lang
run source add --text-file $W/s_$L.txt --title "$T export"; run source list; run source show S001
run source add https://en.wikipedia.org/wiki/Customer_retention
bad source add file:///etc/passwd; bad source add http://127.0.0.1:22/
run claim add "$C1" --kind fact --source S001 --grade B --quote "$C1"
bad claim add "no source" --kind fact; bad claim add "x" --kind fact --source S999
run claim add "${C1}: test" --kind hypothesis --source S001
run claim add "${C1}: conclusion" --kind inference --from C001,C002
run claim annotate --id C001 --note "own export"; run claim supersede "${C1} (rechecked)" --id C001 --reason "recheck" --source S001
run claim rebase; run claim list; run claim list --all; run impact S001; run kb search "retention cohort"
run data profile $W/e_$L.csv; run data cohort $W/e_$L.csv --user user --date date; run data funnel $W/e_$L.csv --steps visit,signup,pay --user user
for s in intake sources research discovery situation options choice strategy validation review; do run step $s done; done
run ab --hypothesis C003 --metric "renewal"
run decision add --title "T" --decision "D" --owner PM --grounds C004 --metric "renewal: 42% -> 45% @2027-06-30" --review 2027-02-01 --trigger "below 42%" --commit "Export | PM | 2027-01-20"
bad decision add --title "T" --decision "D" --owner PM --grounds C999
run decision list; run decision status --id D001 --status accepted; run decision due --on 2027-02-02; run decision rebase --id D001; bad decision rebase; run decision done --id D001 --commitment K1
run question "Q?"; run gap list; run review lock; run check; run calc scaffold; run calc unit-econ; run export; run export --six-pager; run export --deck; run cost; run models; run doctor; bad finish
run audit; bad check --strict --six-pager; bad --project nope status
echo "$L: команд $N, сбоев $F"
rm -rf "$W"; [ $F -eq 0 ]

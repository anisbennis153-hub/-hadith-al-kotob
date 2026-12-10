#!/usr/bin/env bash
# ============================================================
#  ربط الجهاز + الرفع التلقائي إلى المستودع المطلوب
# ============================================================
#  بعد ضغط "Authorize" في المتصفح، يكمل هذا السكربت تلقائيًا:
#    1. ينشئ المستودع  anisbennis153-hub/-hadith-al-kotob
#    2. يدفع الـ47 ملفًا
#  السجل: /tmp/autopush.log
# ============================================================
set -uo pipefail

export GH_CONFIG_DIR="$HOME/.local/ghcfg"
mkdir -p "$GH_CONFIG_DIR"
GH="${GH_BIN:-/tmp/gh/gh}"

OWNER="anisbennis153-hub"
REPO="-hadith-al-kotob"

echo "===== $(date '+%H:%M:%S') start ====="

"$GH" auth login --hostname github.com --git-protocol https --web --scopes repo,workflow
RC=$?
if [[ $RC -ne 0 ]]; then
  echo "AUTH_FAILED rc=$RC"
  exit $RC
fi

echo "AUTH_OK"
TOKEN="$("$GH" auth token)"
echo "TOKEN_LEN=${#TOKEN}"

cd /home/user || exit 1

echo "--- pushing ---"
GITHUB_USER="$OWNER" GITHUB_TOKEN="$TOKEN" REPO_NAME="$REPO" VISIBILITY=public \
  ./push-to-github.sh
RC=$?
echo "PUSH_RC=$RC"
echo "===== $(date '+%H:%M:%S') end ====="
exit $RC

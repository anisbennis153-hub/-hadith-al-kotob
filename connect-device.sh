#!/usr/bin/env bash
# ============================================================
#  ربط الجهاز بـ GitHub — عبر رمز الجهاز (Device Flow)
# ============================================================
#  لا يحتاج مفتاحًا شخصيًا ولا كلمة مرور.
#  تشغيله يعطيك رمزًا من 8 أحرف تفتح به صفحة GitHub مرة واحدة.
#
#      ./connect-device.sh
#
#  بعد الموافقة، يبقى الربط محفوظًا في هذا الجلسة فقط
#  (~/.local/ghcfg — خارج نسخة المشروع، ولا يُحفظ مع الملفات)
# ============================================================
set -uo pipefail

GH="${GH_BIN:-/tmp/gh/gh}"
if [[ ! -x "$GH" ]]; then
  echo "↓ تنزيل أداة GitHub CLI..."
  mkdir -p /tmp/gh && cd /tmp/gh
  curl -sL https://github.com/cli/cli/releases/download/v2.106.1/gh_2.106.1_linux_amd64.tar.gz -o gh.tgz \
    && tar xzf gh.tgz && cp gh_2.106.1_linux_amd64/bin/gh /tmp/gh/gh
  GH=/tmp/gh/gh
fi

# خارج مجلد المشروع حتى لا يُحفظ الرمز داخل نسخة المستودع
export GH_CONFIG_DIR="${GH_CONFIG_DIR:-$HOME/.local/ghcfg}"
mkdir -p "$GH_CONFIG_DIR"

echo "════════════════════════════════════════════════"
echo "  اربط جهازك: افتح الرابط وضع الرمز"
echo "════════════════════════════════════════════════"
"$GH" auth login --hostname github.com --git-protocol https --web --scopes repo,workflow
RC=$?

echo
if [[ $RC -eq 0 ]]; then
  echo "✓ تم الربط"
  "$GH" auth status
else
  echo "✗ لم يكتمل الربط (الرمز ينتهي بعد نحو 15 دقيقة)"
fi
exit $RC

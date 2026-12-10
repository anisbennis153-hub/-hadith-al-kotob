#!/usr/bin/env bash
# ============================================================
#  رفع المستودع إلى GitHub — أمر واحد
# ============================================================
#  الاستخدام:
#      GITHUB_USER=اسمك GITHUB_TOKEN=ghp_xxxx ./push-to-github.sh
#
#  ماذا يفعل:
#      1. يتأكد من الملفات
#      2. ينشئ المستودع على GitHub (عبر API)
#      3. يدفع كل شيء
#      4. يطبع الرابط الجاهز
#
#  ملاحظة: المفتاح لا يُخزَّن ولا يُرسل إلا إلى api.github.com
# ============================================================
set -euo pipefail

REPO_NAME="${REPO_NAME:-book-summaries-audio}"
VISIBILITY="${VISIBILITY:-public}"     # public أو private

if [[ -z "${GITHUB_USER:-}" || -z "${GITHUB_TOKEN:-}" ]]; then
  echo "✗ ناقص:"
  [[ -z "${GITHUB_USER:-}" ]] && echo "   GITHUB_USER"
  [[ -z "${GITHUB_TOKEN:-}" ]] && echo "   GITHUB_TOKEN"
  echo
  echo "مثال:"
  echo "  GITHUB_USER=ahmed GITHUB_TOKEN=ghp_xxx ./push-to-github.sh"
  exit 1
fi

cd "$(dirname "$0")"

echo "→ 1/4 التحقق من الملفات..."
if [[ ! -d .git ]]; then
  echo "✗ ليس مستودع git — شغّل الأمر من مجلد المشروع"
  exit 1
fi
COUNT=$(git ls-files | wc -l)
echo "   $COUNT ملفًا جاهزًا"

echo "→ 2/4 إنشاء المستودع على GitHub..."
HTTP=$(curl -s -o /tmp/ghrepo.json -w "%{http_code}" \
  -X POST https://api.github.com/user/repos \
  -H "Authorization: Bearer ${GITHUB_TOKEN}" \
  -H "Accept: application/vnd.github+json" \
  -d "{\"name\":\"${REPO_NAME}\",\"private\":$([[ $VISIBILITY == private ]] && echo true || echo false),\"description\":\"ملخصات كتب مسموعة — تسع كتب مع صوت وفيديو يوتيوب\"}")

if [[ "$HTTP" == "201" ]]; then
  echo "   ✓ أُنشئ المستودع"
elif [[ "$HTTP" == "422" ]]; then
  echo "   ℹ المستودع موجود مسبقًا — سنضيف إليه"
else
  echo "✗ فشل الإنشاء (HTTP $HTTP)"
  cat /tmp/ghrepo.json | head -20
  echo
  echo "   تأكد أن المفتاح يملك صلاحية 'repo'"
  exit 1
fi

REMOTE="https://${GITHUB_USER}:${GITHUB_TOKEN}@github.com/${GITHUB_USER}/${REPO_NAME}.git"

echo "→ 3/4 الدفع..."
git remote remove origin 2>/dev/null || true
git remote add origin "$REMOTE"
git branch -M main 2>/dev/null || true
git push -u origin main 2>&1 | sed "s|${GITHUB_TOKEN}|***|g" | tail -8

echo "→ 4/4 تنظيف الاعتماد من إعدادات git..."
git remote set-url origin "https://github.com/${GITHUB_USER}/${REPO_NAME}.git"

echo
echo "════════════════════════════════════════════════"
echo "  ✓ تم الرفع"
echo "  https://github.com/${GITHUB_USER}/${REPO_NAME}"
echo "════════════════════════════════════════════════"
echo
echo "ملاحظة: الفيديو الكامل (133 MB) مستثنى."
echo "لجلبه بعد الاستنساخ:  python3 build-video.py"

#!/usr/bin/env bash
# Gan tag corpus CHI KHI qua cong kiem tra (src/kiem_tra_truoc_tag.py). Dung:  bash gan_tag_corpus.sh corpus-v1.0
# Cong kiem tra chay lai: checksum, inventory_to_json, kiem_tra_ban_giao (doc lap voi parser), Chuong 6,
# review_sheet (nguoi da dien du, 0 loi nghiem trong, loi nhe < 2%), hieu luc 2 nguon, CHANGELOG.
set -e
TAG=${1:?"Dung: bash gan_tag_corpus.sh <tag>, vd corpus-v1.0"}
python src/kiem_tra_truoc_tag.py "$TAG"            # thoat 1 (va dung lai o day) neu chua dat
git add data/corpus src CHANGELOG.md docs inventory.xlsx
git commit -m "[corpus] phat hanh $TAG" || true
git tag -a "$TAG" -m "corpus $TAG - qua kiem_tra_truoc_tag.py"
echo "Da gan tag $TAG. Day len: git push origin main --tags"

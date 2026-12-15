#!/bin/sh
# Cloudflare Workers Builds 용 — 워커에 올릴 파일 7개만 public/ 으로 모읍니다.
set -e
rm -rf public
mkdir -p public
cp index.html manifest.webmanifest sw.js \
   icon-192.png icon-512.png icon-maskable-512.png apple-touch-icon.png public/
echo "public/ 준비 완료:"
ls -1 public

#!/bin/sh
# Build and verify the noarch .spk for HEAD into dist/.
# Usage: sh scripts/package-release.sh [tag]   (default tag: v<package.sdn version>)
set -eu

raw_tag="${1:-${RELEASE_TAG:-}}"
published="${RELEASE_PUBLISHED:-false}"
cd "$(git rev-parse --show-toplevel)"
fail() { echo "ERROR: $*" >&2; exit 1; }

# Read one field of the top-level "package:" block as committed at HEAD.
field() {
  git show HEAD:package.sdn | awk -v key="$1:" '
    /^[^ #]/ { in_pkg = ($1 == "package:") }
    in_pkg && $1 == key { sub(/^ *[^:]*: */, ""); gsub(/["\r]/, ""); print; exit }'
}
name=$(field name); pkg_version=$(field version); license=$(field license); main=$(field main)
for v in "$name" "$pkg_version" "$license" "$main"; do
  [ -n "$v" ] || fail "package.sdn needs name, version, license and main"
done

version="${raw_tag:-$pkg_version}"; version="${version#v}"
case "$version" in
  [!0-9A-Za-z]*|*[!0-9A-Za-z._+-]*|'') fail "invalid version '$version'" ;;
esac
tag="v$version"
case "$version" in *-*) prerelease=true ;; *) prerelease=false ;; esac

spk="$name-$version-noarch.spk"
sha="$spk.sha256"
commit=$(git rev-parse HEAD)
epoch=$(git log -1 --format=%ct)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
rm -rf dist
mkdir -p dist "$work/root"

# Tracked files only, so nothing from the working directory can leak in.
git ls-tree -r --name-only HEAD | grep -Ev '^(\.github/|\.gitignore$|scripts/)' | LC_ALL=C sort > "$work/expected"
git archive --format=tar --mtime="@$epoch" 'HEAD^{tree}' \
  . ':(exclude).github' ':(exclude).gitignore' ':(exclude)scripts' > "$work/pkg.tar"
gzip -n -9 < "$work/pkg.tar" > "dist/$spk"
(cd dist && sha256sum "$spk" | sed 's/ \*/  /' > "$sha" && sha256sum -c "$sha")

# Clean-room verification of the finished archive.
tar -tzf "dist/$spk" | grep -v '/$' | LC_ALL=C sort > "$work/actual"
diff "$work/expected" "$work/actual" || fail "archive contents differ from the tracked files"
tar -xzf "dist/$spk" -C "$work/root"
for f in package.sdn LICENSE README.md "$main"; do
  [ -s "$work/root/$f" ] || fail "$f missing or empty in $spk"
done

cat > dist/release-manifest.sdn <<MANIFEST
release_manifest:
  schema_version: 1
  package_name: $name
  package_version: $pkg_version
  version: $version
  tag: $tag
  license: $license
  target: noarch
  artifact: $spk
  checksum_file: $sha
  sha256: $(cut -d' ' -f1 "dist/$sha")
  size_bytes: $(wc -c < "dist/$spk" | tr -d ' ')
  file_count: $(wc -l < "$work/actual" | tr -d ' ')
  source_commit: $commit
  source_date_epoch: $epoch
  prerelease: $prerelease
  published: $published
MANIFEST
cat dist/release-manifest.sdn

if [ -n "${GITHUB_OUTPUT:-}" ]; then
  {
    echo "tag=$tag"
    echo "prerelease=$prerelease"
    echo "spk_name=$spk"
    echo "sha_name=$sha"
    echo "artifact_name=$name-$version-noarch"
  } >> "$GITHUB_OUTPUT"
fi

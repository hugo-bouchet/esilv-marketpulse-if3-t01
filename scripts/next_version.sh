#!/usr/bin/env bash
# Computes the next SemVer version from the Conventional Commits since the last tag.
# Prints the version and, inside GitHub Actions, writes next=<version> to $GITHUB_OUTPUT.
# (Script provided in lab 13.)
set -euo pipefail

# Last version tag, or v0.0.0 if the repository has none yet
last_tag() {
  git describe --tags --abbrev=0 --match 'v*' 2>/dev/null || echo v0.0.0
}

# Commit messages (subject + body) since a given tag
commits_since() {
  if [ "$1" = v0.0.0 ]; then
    git log --format='%s%n%b'
  else
    git log "$1..HEAD" --format='%s%n%b'
  fi
}

# Reads the messages on stdin, prints: major | minor | patch | none
bump_type() {
  local log
  log=$(cat)
  if grep -qE '^[a-z]+(\(.+\))?!:|BREAKING CHANGE' <<< "$log"; then echo major
  elif grep -qE '^feat(\(.+\))?:' <<< "$log"; then echo minor
  elif grep -qE '^fix(\(.+\))?:' <<< "$log"; then echo patch
  else echo none
  fi
}

# next_version v1.4.2 minor -> v1.5.0
next_version() {
  local major minor patch
  IFS=. read -r major minor patch <<< "${1#v}"
  case "$2" in
    major) echo "v$((major + 1)).0.0" ;;
    minor) echo "v$major.$((minor + 1)).0" ;;
    patch) echo "v$major.$minor.$((patch + 1))" ;;
  esac
}

main() {
  local last type next
  last=$(last_tag)
  type=$(commits_since "$last" | bump_type)

  if [ "$type" = none ]; then
    echo "No feat/fix commit since $last: no release."
    return 0
  fi

  next=$(next_version "$last" "$type")
  echo "Last: $last -> Next: $next ($type)"

  # Inside GitHub Actions, pass the result on to the next jobs
  if [ -n "${GITHUB_OUTPUT:-}" ]; then
    echo "next=$next" >> "$GITHUB_OUTPUT"
  fi
}

# main only runs when the script is executed, not when it is sourced
if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
  main "$@"
fi

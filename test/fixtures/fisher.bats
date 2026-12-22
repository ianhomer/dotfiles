#!/usr/bin/env bats

load test_helper

root="${BATS_TEST_DIRNAME}/../.."
plugins="${root}/dotfiles/fish/.config/fish/fish_plugins"

@test "fisher : every plugin should be pinned to a commit SHA" {
  run grep -vE '^[^@[:space:]]+@[0-9a-f]{40}$' "$plugins"
  assert_output ""
  assert_equal $status 1
}

@test "fisher : bootstrap SHA should match the pinned fisher plugin" {
  sha=$(sed -n 's/^set fisher_sha //p' "${root}/bin/dotme-fisher")
  run grep -x "jorgebucaran/fisher@${sha}" "$plugins"
  assert_equal $status 0
}

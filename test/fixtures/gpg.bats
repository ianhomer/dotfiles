#!/usr/bin/env bats

load test_helper

setup() {
  export HOME="${BATS_TEST_TMPDIR}/home"
  unset XDG_CONFIG_HOME GIT_CONFIG_GLOBAL
  stubs="${BATS_TEST_TMPDIR}/stubs"
  mkdir -p "$HOME/.config/git" "$stubs"
  printf '#!/bin/sh\nexit 0\n' >"$stubs/gpg"
  cp "$stubs/gpg" "$stubs/gpgconf"
  chmod +x "$stubs/gpg" "$stubs/gpgconf"
  export PATH="$stubs:$PATH"
  git config --file "$HOME/.gitconfig" user.signingkey ABC123
  ln -s ../../.dotfiles/dotfiles/git/.config/git/config "$HOME/.config/git/config"
}

@test "dotme-gpg : should replace a broken link and turn signing on" {
  run dotme-gpg
  assert_success
  run git config --type=bool commit.gpgsign
  assert_output "true"
}

@test "dotme-gpg : should not link git config when signing fails" {
  printf '#!/bin/sh\n[ "$1" = "--list-secret-keys" ]\n' >"$stubs/gpg"
  run dotme-gpg
  assert_failure
  assert [ ! -e "$HOME/.config/git/config" ]
}

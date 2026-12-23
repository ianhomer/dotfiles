#!/usr/bin/env bats

load test_helper

# shim -u writes to HOME, so keep the real shim cache out of reach
setup() {
  export HOME="${BATS_TEST_TMPDIR}/home"
}

@test "shim : should output correct number of variables" {
  run shim
  assert_equal ${#lines[@]} 12
}

@test "shim : should update without error" {
  shim -u
}

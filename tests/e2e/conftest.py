"""Shared setup for e2e tests."""

from hermes_cli.version_info import _reset_version_info_cache

# E2E tests compare against real hermes processes, which resolve the checkout's real
# identity; drop the root conftest's seeded version so in-process lookups agree.
_reset_version_info_cache()

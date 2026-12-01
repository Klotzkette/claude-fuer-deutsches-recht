"""Bind the immutable Actions artifact to the successful build, then recheck its bytes."""

import argparse
from hashlib import sha256
from pathlib import Path

from release_asset_common import is_release_asset, read_checksums, sha256_file

CHECKSUMS = "checksums-sha256.txt"


def fingerprint(staging: Path) -> str:
    """Hash group names and the exact checksum manifest of each staged release."""
    manifests = []
    for group in sorted(staging.iterdir()):
        checksums = group / CHECKSUMS
        if group.is_symlink() or not group.is_dir() or checksums.is_symlink() or not checksums.is_file():
            raise ValueError(f"Invalid staged release directory: {group}")
        manifests.append(f"{sha256_file(checksums)}  {group.name}/{CHECKSUMS}\n")
    if not manifests:
        raise ValueError("Empty release staging directory")
    return sha256("".join(manifests).encode("utf-8")).hexdigest()


def verify(staging: Path, expected: str) -> None:
    if fingerprint(staging) != expected:
        raise ValueError("Downloaded manifests differ from the successful build")
    for group in staging.iterdir():
        manifest = group / CHECKSUMS
        hashes = read_checksums(manifest)
        files = list(group.iterdir())
        if {path.name for path in files} != set(hashes) | {CHECKSUMS} or not all(is_release_asset(path) for path in files):
            raise ValueError(f"{group.name}: incomplete or unexpected release files")
        for name, digest in hashes.items():
            if sha256_file(group / name) != digest:
                raise ValueError(f"{group.name}/{name}: downloaded bytes differ from the build")
        # Actions extracts fresh files in arbitrary order. The uploader also checks
        # that no asset was modified after its last successful checksum verification.
        manifest.touch()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("staging", type=Path)
    parser.add_argument("--verify", metavar="BUILD_DIGEST")
    args = parser.parse_args()
    if args.verify is None:
        print(fingerprint(args.staging))
    else:
        verify(args.staging, args.verify)

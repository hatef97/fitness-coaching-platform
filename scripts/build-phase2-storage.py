"""Build the approved MinIO source with a verified local Go toolchain.

Build artifacts stay in ignored .tools; no live data or existing Docker state is
deleted. Cross-compilation on the host avoids a Go build in the 2 GiB Docker VM.
"""
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import tarfile
import urllib.request
import zipfile
import stat

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def linked(path):
    return path.is_symlink() or path.is_junction()


def owned_build_path(path):
    relative = path.absolute().relative_to(ROOT)
    current = ROOT
    for part in relative.parts:
        current = current / part
        if linked(current):
            raise RuntimeError("Refusing linked build destination")
    if not path.resolve().is_relative_to(ROOT.resolve()):
        raise RuntimeError("Build destination escapes workspace")


def verify_archive_tree(archive, destination):
    """Compare all cached build inputs to the verified archive, including extras."""
    if linked(destination):
        raise RuntimeError("Linked source/toolchain cache")
    expected = set()

    def check(name, is_directory, stream=None):
        path = destination / name
        if not path.resolve().is_relative_to(destination.resolve()) or linked(path):
            raise RuntimeError("Unsafe source archive/cache path")
        if is_directory:
            if not path.is_dir():
                raise RuntimeError("Incomplete source cache")
        else:
            expected.add(path)
            if not path.is_file() or digest(path) != hashlib.file_digest(stream, "sha256").hexdigest():
                raise RuntimeError("Modified or incomplete source cache")

    if zipfile.is_zipfile(archive):
        with zipfile.ZipFile(archive) as bundle:
            for member in bundle.infolist():
                if stat.S_ISLNK(member.external_attr >> 16):
                    raise RuntimeError("Linked source archive input")
                if member.is_dir():
                    check(member.filename, True)
                else:
                    with bundle.open(member) as stream:
                        check(member.filename, False, stream)
    else:
        with tarfile.open(archive) as bundle:
            for member in bundle:
                if member.isdir():
                    check(member.name, True)
                elif member.isfile():
                    with bundle.extractfile(member) as stream:
                        check(member.name, False, stream)
                else:
                    raise RuntimeError("Nonregular source archive input")
    for path in destination.rglob("*"):
        if linked(path) or (path.is_file() and path not in expected):
            raise RuntimeError("Unexpected source cache input")


def verified_download(url, target, expected):
    owned_build_path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        request = urllib.request.Request(url, headers={"User-Agent": "hamghadam-phase2-build"})
        with urllib.request.urlopen(request, timeout=60) as response, target.open("xb") as out:
            shutil.copyfileobj(response, out, length=1024 * 1024)
    if digest(target) != expected:
        raise RuntimeError("Build artifact checksum mismatch; cache preserved for inspection")


def build_environment(work, toolchain):
    environment = {key: value for key, value in os.environ.items() if not key.upper().startswith("GO")}
    environment.update({"GOENV": "off", "GOWORK": "off", "GOTOOLCHAIN": "local",
        "GOROOT": str(toolchain / "go"), "GOCACHEPROG": "",
        "GOOS": "linux", "GOARCH": "amd64", "CGO_ENABLED": "0",
        "GOMAXPROCS": "2", "GOMEMLIMIT": "768MiB", "GOPRIVATE": "", "GONOSUMDB": "",
        "GOSUMDB": "sum.golang.org", "GOPROXY": "https://proxy.golang.org,direct",
        "GOFLAGS": "", "GOEXPERIMENT": "", "GO111MODULE": "on", "GOINSECURE": "",
        "GOCACHE": str(work / "go-cache"), "GOMODCACHE": str(work / "go-mod-cache")})
    return environment


def main():
    pins = json.loads((ROOT / "infra/minio/source-lock.json").read_text())
    work = ROOT / ".tools/phase2-build"
    owned_build_path(work)
    downloads = work / "downloads"
    toolchain = work / "toolchain"
    owned_build_path(toolchain)
    if platform.system() == "Windows":
        archive = downloads / "go1.26.11.windows-amd64.zip"
        verified_download(pins["go_windows_url"], archive, pins["go_windows_sha256"])
        go = str(toolchain / "go/bin/go.exe")
        if not Path(go).exists():
            with zipfile.ZipFile(archive) as bundle:
                for name in bundle.namelist():
                    if not (toolchain / name).resolve().is_relative_to(toolchain.resolve()):
                        raise RuntimeError("Unsafe toolchain archive member")
                bundle.extractall(toolchain)
    elif platform.system() == "Linux" and platform.machine() in {"x86_64", "amd64"}:
        archive = downloads / "go1.26.11.linux-amd64.tar.gz"
        verified_download(pins["go_linux_url"], archive, pins["go_linux_sha256"])
        go = str(toolchain / "go/bin/go")
        if not Path(go).exists():
            with tarfile.open(archive) as bundle:
                bundle.extractall(toolchain, filter="data")
    else:
        raise RuntimeError("This locked build supports Windows/Linux amd64 hosts")
    print("Verifying pinned toolchain archive and extracted files", flush=True)
    verify_archive_tree(archive, toolchain)
    # Do not inherit executable selectors or external cache programs from Go's
    # ambient configuration, including the preliminary version check.
    environment = build_environment(work, toolchain)
    version = subprocess.check_output([go, "version"], env=environment, text=True).strip()
    if version.split()[2] != pins["go_version"]:
        raise RuntimeError("Go version does not match the approved build lock")
    archive = downloads / "minio-7aac2a2.tar.gz"
    verified_download(pins["source_url"], archive, pins["source_sha256"])
    sources = work / "source"
    owned_build_path(sources)
    source = sources / ("minio-" + pins["source_commit"])
    if not source.exists():
        with tarfile.open(archive) as bundle:
            bundle.extractall(sources, filter="data")
    print("Verifying pinned MinIO source archive and extracted files", flush=True)
    verify_archive_tree(archive, sources)
    context = work / "minio"
    owned_build_path(context)
    context.mkdir(parents=True, exist_ok=True)
    # Go's checksum downloader authenticates new modules; verify any previously
    # extracted dependencies too, since readonly only protects go.mod/go.sum.
    print("Verifying cached Go modules before compilation", flush=True)
    subprocess.run([go, "mod", "verify"], cwd=source, env=environment, check=True)
    subprocess.run([go, "build", "-mod=readonly", "-p=1", "-trimpath", "-buildvcs=false", "-ldflags=-s -w -buildid=", "-o", str(context / "minio"), "."], cwd=source, env=environment, check=True)
    verify_archive_tree(archive, sources)
    shutil.copyfile(source / "LICENSE", context / "LICENSE")
    manifest = {**pins, "compiler": version, "source_and_toolchain_verified": True, "binary_sha256": digest(context / "minio")}
    (context / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    subprocess.run(["docker", "build", "--network=none", "-f", str(ROOT / "infra/minio/Dockerfile"), "-t", pins["image"], str(context)], check=True)
    print(json.dumps(manifest))


if __name__ == "__main__":
    main()

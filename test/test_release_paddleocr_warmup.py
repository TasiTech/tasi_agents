from pathlib import Path

from scripts.release.make_paddleocr_warmup_pdf import main


ROOT_DIR = Path(__file__).resolve().parents[1]


def test_make_paddleocr_warmup_pdf(tmp_path: Path, monkeypatch) -> None:
    output = tmp_path / "warmup.pdf"
    monkeypatch.setattr("sys.argv", ["make_paddleocr_warmup_pdf.py", str(output)])

    main()

    content = output.read_bytes()
    assert content.startswith(b"%PDF-1.4")
    assert b"PaddleOCR offline warmup" in content
    assert b"%%EOF" in content


def test_paddleocr_warmup_uses_paddlex_default_cache_home() -> None:
    build_script = (ROOT_DIR / "scripts" / "release" / "build.sh").read_text(encoding="utf-8")
    dockerfile = (ROOT_DIR / "docker" / "Dockerfile.api").read_text(encoding="utf-8")

    assert 'PADDLEOCR_CACHE_HOME="/root/.paddlex"' in build_script
    assert "Default: /root/.paddlex" in build_script
    assert "ARG PADDLEOCR_CACHE_HOME=/root/.paddlex" in dockerfile


def test_build_script_stages_host_paddleocr_warmup_input() -> None:
    build_script = (ROOT_DIR / "scripts" / "release" / "build.sh").read_text(encoding="utf-8")
    dockerfile = (ROOT_DIR / "docker" / "Dockerfile.api").read_text(encoding="utf-8")

    assert 'PADDLEOCR_WARMUP_HOST_INPUT="$(resolve_host_file "${PADDLEOCR_WARMUP_INPUT}")"' in build_script
    assert 'cp "${PADDLEOCR_WARMUP_HOST_INPUT}" "${PADDLEOCR_WARMUP_CONTEXT_DIR}/input.pdf"' in build_script
    assert 'PADDLEOCR_WARMUP_INPUT="/tmp/paddleocr-warmup-input.pdf"' in build_script
    assert '--build-arg "PADDLEOCR_WARMUP_CONTEXT_INPUT=${PADDLEOCR_WARMUP_CONTEXT_INPUT}"' in build_script
    assert "ARG PADDLEOCR_WARMUP_CONTEXT_INPUT=scripts/release/make_paddleocr_warmup_pdf.py" in dockerfile
    assert "COPY ${PADDLEOCR_WARMUP_CONTEXT_INPUT} /tmp/paddleocr-warmup-input.pdf" in dockerfile


def test_build_script_supports_positional_platform_and_apt_mirror() -> None:
    build_script = (ROOT_DIR / "scripts" / "release" / "build.sh").read_text(encoding="utf-8")
    dockerfile = (ROOT_DIR / "docker" / "Dockerfile.api").read_text(encoding="utf-8")
    vllm_dockerfile = (ROOT_DIR / "docker" / "Dockerfile.vllm-runtime").read_text(encoding="utf-8")
    ascend_dockerfile = (ROOT_DIR / "docker" / "Dockerfile.vllm-ascend").read_text(encoding="utf-8")

    assert 'if normalized_platform="$(normalize_platform "$1")"; then' in build_script
    assert 'APT_MIRROR_PRESET="${APT_MIRROR:-aliyun}"' in build_script
    assert "http://mirrors.aliyun.com/ubuntu-ports" in build_script
    assert "http://mirrors.cloud.aliyuncs.com/ubuntu-ports" in build_script
    assert 'DOCKER_BUILD_NETWORK="${DOCKER_BUILD_NETWORK:-host}"' in build_script
    assert 'DOCKER_BUILD_COMMON_ARGS+=(--network "${DOCKER_BUILD_NETWORK}")' in build_script
    assert '"${DOCKER_BUILD_COMMON_ARGS[@]}"' in build_script
    assert '--build-arg "APT_MIRROR=${APT_MIRROR}"' in build_script
    assert "ARG APT_MIRROR=" in dockerfile
    assert "ports.ubuntu.com/ubuntu-ports" in dockerfile
    assert "ARG APT_MIRROR=" in vllm_dockerfile
    assert "ARG APT_MIRROR=" in ascend_dockerfile
